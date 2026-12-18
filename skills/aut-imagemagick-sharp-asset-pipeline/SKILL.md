---
name: aut-imagemagick-sharp-asset-pipeline
description: >-
  Use when: Generating responsive web image variants (`400w`, `800w`, `1600w`) in WebP and AVIF from high-res source photography. Builds high-throughput image processing pipelines using Sharp (Node.js) or ImageMagick v7 (`magick`) to resize responsive srcset variants, convert to WebP/AVIF, strip EXIF PII, and apply watermarks. Produces: Idempotent Sharp or ImageMagick v7 batch script with `--dry-run` and concurrency cap. | Kích hoạt khi cần: Tối ưu ảnh hàng loạt: đổi kích thước, chuyển WebP/AVIF và đóng Watermark - Xây dựng pipeline xử lý ảnh hiệu năng cao với Sharp (Node.js) hoặc ImageMagick v7 để tạo ảnh responsive srcset, chuyển sang WebP/AVIF, xóa EXIF cá nhân và đóng watermark..
---

# Batch Image Resizing, WebP/AVIF Conversion, and Watermarking (Tối ưu ảnh hàng loạt: đổi kích thước, chuyển WebP/AVIF và đóng Watermark)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Workflow Automation & Scripting | **Repository:** `vbc-official/aut-imagemagick-sharp-asset-pipeline`
> **VI Summary:** Xây dựng pipeline xử lý ảnh hiệu năng cao với Sharp (Node.js) hoặc ImageMagick v7 để tạo ảnh responsive srcset, chuyển sang WebP/AVIF, xóa EXIF cá nhân và đóng watermark.

## 1. When to Use / Khi nào kích hoạt
- Generating responsive web image variants (`400w`, `800w`, `1600w`) in WebP and AVIF from high-res source photography.
- Stripping sensitive GPS/camera EXIF metadata while preserving ICC color profiles and EXIF orientation.
- Batch-watermarking product or portfolio images with consistent relative sizing and opacity.
- Migrating slow single-threaded shell loops to parallel Sharp/libvips or `magick` pipelines.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Auto-orient (`-auto-orient` in ImageMagick, `.rotate()` in Sharp) BEFORE stripping metadata so portrait photos do not flip sideways.
- Strip GPS/camera PII (`-strip` or Sharp default) while retaining sRGB/ICC color profiles when color accuracy matters.
- Never upscale small source images beyond their native dimensions (`withoutEnlargement: true` or `>` geometry flag in ImageMagick).
- Keep master originals untouched in an `originals/` or `raw/` folder and write all derived assets to a versioned output tree.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Source Images & Formats** | Input directory and supported extensions (`.jpg`, `.png`, `.tiff`, `.heic`, `.webp`). |
| **Target Sizes & Formats** | Breakpoints (e.g., `480`, `960`, `1920` px wide), output formats (`webp`, `avif`, `jpeg`), and quality settings. |
| **Metadata & Color Policy** | Whether to strip all EXIF/GPS tags, preserve copyright/ICC profiles, and convert to sRGB. |
| **Watermark Spec (Optional)** | Logo PNG or text overlay, corner gravity (`southeast`), margin percentage, and opacity. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- ImageMagick v7 binary: use `magick` (not deprecated `convert` on Windows, which conflicts with the NTFS `convert.exe` utility).
- No-upscale geometry: `1600x1600>` shrinks images larger than 1600px while preserving aspect ratio and leaving smaller images intact.
- WebP/AVIF quality baseline: WebP `q=80-85` and AVIF `q=50-60` typically yield 30-60% smaller files than JPEG `q=85`.
- Skip-if-larger: if a converted WebP/AVIF is larger than the optimized source PNG/JPEG, log and keep the smaller format.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Stripping EXIF before auto-orienting, causing vertical smartphone photos to render rotated 90 degrees.
- [!] Running `convert` on Windows PowerShell/CMD and accidentally invoking `C:\Windows\System32\convert.exe`.
- [!] Processing dozens of 40MB TIFFs in parallel without concurrency limits, exhausting RAM.

### Verification Checklist
- [ ] Idempotent Sharp or ImageMagick v7 batch script with `--dry-run` and concurrency cap.
- [ ] Auto-orientation and sRGB normalization applied prior to resizing.
- [ ] EXIF/GPS PII stripped and verified with `exiftool` or metadata inspection.
- [ ] Summary report of generated variants, skipped upscales, and byte savings.
