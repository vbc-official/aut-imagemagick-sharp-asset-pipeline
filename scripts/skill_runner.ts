import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
