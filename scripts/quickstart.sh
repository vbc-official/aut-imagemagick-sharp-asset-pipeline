#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="236"
SKILL_SLUG="aut-imagemagick-sharp-asset-pipeline"
REPO_URL="https://github.com/vbc-official/aut-imagemagick-sharp-asset-pipeline.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Source Images & Formats" "Input directory and supported extensions (`.jpg`, `.png`, `.tiff`, `.heic`, `.webp`)."
  printf '  - %s: %s\n' "Target Sizes & Formats" "Breakpoints (e.g., `480`, `960`, `1920` px wide), output formats (`webp`, `avif`, `jpeg`), and quality settings."
  printf '  - %s: %s\n' "Metadata & Color Policy" "Whether to strip all EXIF/GPS tags, preserve copyright/ICC profiles, and convert to sRGB."
  printf '  - %s: %s\n' "Watermark Spec (Optional)" "Logo PNG or text overlay, corner gravity (`southeast`), margin percentage, and opacity."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Idempotent Sharp or ImageMagick v7 batch script with `--dry-run` and concurrency cap."
  printf '%s\n' "2. [ ] Auto-orientation and sRGB normalization applied prior to resizing."
  printf '%s\n' "3. [ ] EXIF/GPS PII stripped and verified with `exiftool` or metadata inspection."
  printf '%s\n' "4. [ ] Summary report of generated variants, skipped upscales, and byte savings."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
