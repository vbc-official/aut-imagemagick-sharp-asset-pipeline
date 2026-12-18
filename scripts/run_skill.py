#!/usr/bin/env python3
"""Python runner and input validator for aut-imagemagick-sharp-asset-pipeline."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "236",
  "slug": "aut-imagemagick-sharp-asset-pipeline",
  "title": "Batch Image Resizing, WebP/AVIF Conversion, and Watermarking",
  "description": "Builds high-throughput image processing pipelines using Sharp (Node.js) or ImageMagick v7 (`magick`) to resize responsive srcset variants, convert to WebP/AVIF, strip EXIF PII, and apply watermarks.",
  "category": "Workflow Automation & Scripting",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Source Images & Formats",
      "detail": "Input directory and supported extensions (`.jpg`, `.png`, `.tiff`, `.heic`, `.webp`)."
    },
    {
      "field": "Target Sizes & Formats",
      "detail": "Breakpoints (e.g., `480`, `960`, `1920` px wide), output formats (`webp`, `avif`, `jpeg`), and quality settings."
    },
    {
      "field": "Metadata & Color Policy",
      "detail": "Whether to strip all EXIF/GPS tags, preserve copyright/ICC profiles, and convert to sRGB."
    },
    {
      "field": "Watermark Spec (Optional)",
      "detail": "Logo PNG or text overlay, corner gravity (`southeast`), margin percentage, and opacity."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Select Engine and Configure Concurrency",
      "actions": [
        "Use Node.js `sharp` (libvips) for high-speed web asset pipelines or ImageMagick v7 (`magick`) for complex compositing/CLI scripts.",
        "Bound worker concurrency (e.g., `p-limit(4)` or `xargs -P 4`) to prevent OOM spikes on 50MP+ source files."
      ]
    },
    {
      "stepTitle": "Normalize Orientation and Color Space",
      "actions": [
        "Apply `.rotate()` (Sharp) or `-auto-orient` (ImageMagick) as the first step in the pipeline.",
        "Convert CMYK or wide-gamut profiles to `srgb` for consistent browser rendering."
      ]
    },
    {
      "stepTitle": "Resize Without Upscaling and Convert Formats",
      "actions": [
        "Resize using `withoutEnlargement: true` (Sharp) or `1920x1920>` (ImageMagick) so smaller images are never stretched.",
        "Encode WebP (`quality: 82`) and AVIF (`quality: 55`, `effort: 4`) alongside fallback JPEG/PNG if required."
      ]
    },
    {
      "stepTitle": "Apply Watermark and Strip PII",
      "actions": [
        "Scale watermark proportionally to target width (e.g. 15% of image width) and composite with explicit gravity and margin.",
        "Omit GPS/device EXIF tags from outputs while optionally keeping ICC profile (`keepIccProfile()` in Sharp)."
      ]
    },
    {
      "stepTitle": "Verify Outputs and Size Savings",
      "actions": [
        "Inspect sample outputs for orientation, crispness, transparency handling, and watermark placement.",
        "Log total input bytes vs. output bytes and verify zero GPS tags remain (`exiftool -gps:all`)."
      ]
    }
  ],
  "rules": [
    "ImageMagick v7 binary: use `magick` (not deprecated `convert` on Windows, which conflicts with the NTFS `convert.exe` utility).",
    "No-upscale geometry: `1600x1600>` shrinks images larger than 1600px while preserving aspect ratio and leaving smaller images intact.",
    "WebP/AVIF quality baseline: WebP `q=80-85` and AVIF `q=50-60` typically yield 30-60% smaller files than JPEG `q=85`.",
    "Skip-if-larger: if a converted WebP/AVIF is larger than the optimized source PNG/JPEG, log and keep the smaller format."
  ],
  "pitfalls": [
    "Stripping EXIF before auto-orienting, causing vertical smartphone photos to render rotated 90 degrees.",
    "Running `convert` on Windows PowerShell/CMD and accidentally invoking `C:\\Windows\\System32\\convert.exe`.",
    "Processing dozens of 40MB TIFFs in parallel without concurrency limits, exhausting RAM."
  ],
  "checklist": [
    "Idempotent Sharp or ImageMagick v7 batch script with `--dry-run` and concurrency cap.",
    "Auto-orientation and sRGB normalization applied prior to resizing.",
    "EXIF/GPS PII stripped and verified with `exiftool` or metadata inspection.",
    "Summary report of generated variants, skipped upscales, and byte savings."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
