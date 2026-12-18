# Batch Image Resizing, WebP/AVIF Conversion, and Watermarking (Tối ưu ảnh hàng loạt: đổi kích thước, chuyển WebP/AVIF và đóng Watermark)

> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-imagemagick-sharp-asset-pipeline` | **License:** MIT

- **EN:** Builds high-throughput image processing pipelines using Sharp (Node.js) or ImageMagick v7 (`magick`) to resize responsive srcset variants, convert to WebP/AVIF, strip EXIF PII, and apply watermarks.
- **VI:** **Tối ưu ảnh hàng loạt: đổi kích thước, chuyển WebP/AVIF và đóng Watermark** - Xây dựng pipeline xử lý ảnh hiệu năng cao với Sharp (Node.js) hoặc ImageMagick v7 để tạo ảnh responsive srcset, chuyển sang WebP/AVIF, xóa EXIF cá nhân và đóng watermark.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Batch Image Resizing, WebP/AVIF Conversion, and Watermarking** (**Tối ưu ảnh hàng loạt: đổi kích thước, chuyển WebP/AVIF và đóng Watermark**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Generating responsive web image variants (`400w`, `800w`, `1600w`) in WebP and AVIF from high-res source photography.
- Stripping sensitive GPS/camera EXIF metadata while preserving ICC color profiles and EXIF orientation.
- Batch-watermarking product or portfolio images with consistent relative sizing and opacity.
- Migrating slow single-threaded shell loops to parallel Sharp/libvips or `magick` pipelines.

**Sample Prompts (EN / VI):**
- *"Use `aut-imagemagick-sharp-asset-pipeline` to execute Batch Image Resizing, WebP/AVIF Conversion, and Watermarking for my current project."*
- *"Áp dụng skill `aut-imagemagick-sharp-asset-pipeline` (Tối ưu ảnh hàng loạt: đổi kích thước, chuyển WebP/AVIF và đóng Watermark) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Batch Image Resizing, WebP/AVIF Conversion, and Watermarking."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Auto-orient (`-auto-orient` in ImageMagick, `.rotate()` in Sharp) BEFORE stripping metadata so portrait photos do not flip sideways.
- Strip GPS/camera PII (`-strip` or Sharp default) while retaining sRGB/ICC color profiles when color accuracy matters.
- Never upscale small source images beyond their native dimensions (`withoutEnlargement: true` or `>` geometry flag in ImageMagick).
- Keep master originals untouched in an `originals/` or `raw/` folder and write all derived assets to a versioned output tree.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Source Images & Formats** | Input directory and supported extensions (`.jpg`, `.png`, `.tiff`, `.heic`, `.webp`). |
| **Target Sizes & Formats** | Breakpoints (e.g., `480`, `960`, `1920` px wide), output formats (`webp`, `avif`, `jpeg`), and quality settings. |
| **Metadata & Color Policy** | Whether to strip all EXIF/GPS tags, preserve copyright/ICC profiles, and convert to sRGB. |
| **Watermark Spec (Optional)** | Logo PNG or text overlay, corner gravity (`southeast`), margin percentage, and opacity. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Source Images & Formats": "<Input directory and supported extensions (`.jpg`>",
  "Target Sizes & Formats": "<Breakpoints (e.g., `480`, `960`, `1920` px wide)>",
  "Metadata & Color Policy": "<Whether to strip all EXIF/GPS tags, preserve cop>",
  "Watermark Spec (Optional)": "<Logo PNG or text overlay, corner gravity (`south>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Select Engine and Configure Concurrency
  - Use Node.js `sharp` (libvips) for high-speed web asset pipelines or ImageMagick v7 (`magick`) for complex compositing/CLI scripts.
  - Bound worker concurrency (e.g., `p-limit(4)` or `xargs -P 4`) to prevent OOM spikes on 50MP+ source files.

### Step 2: Normalize Orientation and Color Space
  - Apply `.rotate()` (Sharp) or `-auto-orient` (ImageMagick) as the first step in the pipeline.
  - Convert CMYK or wide-gamut profiles to `srgb` for consistent browser rendering.

### Step 3: Resize Without Upscaling and Convert Formats
  - Resize using `withoutEnlargement: true` (Sharp) or `1920x1920>` (ImageMagick) so smaller images are never stretched.
  - Encode WebP (`quality: 82`) and AVIF (`quality: 55`, `effort: 4`) alongside fallback JPEG/PNG if required.

### Step 4: Apply Watermark and Strip PII
  - Scale watermark proportionally to target width (e.g. 15% of image width) and composite with explicit gravity and margin.
  - Omit GPS/device EXIF tags from outputs while optionally keeping ICC profile (`keepIccProfile()` in Sharp).

### Step 5: Verify Outputs and Size Savings
  - Inspect sample outputs for orientation, crispness, transparency handling, and watermark placement.
  - Log total input bytes vs. output bytes and verify zero GPS tags remain (`exiftool -gps:all`).

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- ImageMagick v7 binary: use `magick` (not deprecated `convert` on Windows, which conflicts with the NTFS `convert.exe` utility).
- No-upscale geometry: `1600x1600>` shrinks images larger than 1600px while preserving aspect ratio and leaving smaller images intact.
- WebP/AVIF quality baseline: WebP `q=80-85` and AVIF `q=50-60` typically yield 30-60% smaller files than JPEG `q=85`.
- Skip-if-larger: if a converted WebP/AVIF is larger than the optimized source PNG/JPEG, log and keep the smaller format.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Stripping EXIF before auto-orienting, causing vertical smartphone photos to render rotated 90 degrees.
- [!] Running `convert` on Windows PowerShell/CMD and accidentally invoking `C:\Windows\System32\convert.exe`.
- [!] Processing dozens of 40MB TIFFs in parallel without concurrency limits, exhausting RAM.

### Verification Checklist
- [ ] Idempotent Sharp or ImageMagick v7 batch script with `--dry-run` and concurrency cap.
- [ ] Auto-orientation and sRGB normalization applied prior to resizing.
- [ ] EXIF/GPS PII stripped and verified with `exiftool` or metadata inspection.
- [ ] Summary report of generated variants, skipped upscales, and byte savings.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/aut-imagemagick-sharp-asset-pipeline.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\aut-imagemagick-sharp-asset-pipeline` (Windows) or `~/.gemini/config/plugins/aut-imagemagick-sharp-asset-pipeline` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/aut-imagemagick-sharp-asset-pipeline/` into `.agents/skills/aut-imagemagick-sharp-asset-pipeline` or `.claude/skills/aut-imagemagick-sharp-asset-pipeline`.

### Repository Layout / Cấu trúc tệp
```text
aut-imagemagick-sharp-asset-pipeline/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/aut-imagemagick-sharp-asset-pipeline/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
