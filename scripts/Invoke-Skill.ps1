<#
.SYNOPSIS
PowerShell runner for standalone skill repository aut-imagemagick-sharp-asset-pipeline.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/aut-imagemagick-sharp-asset-pipeline'
)

$ErrorActionPreference = 'Stop'
$SkillId = '236'
$SkillSlug = 'aut-imagemagick-sharp-asset-pipeline'
$RepoUrl = 'https://github.com/vbc-official/aut-imagemagick-sharp-asset-pipeline.git'

$RequiredInputs = @(
    @{ Field = 'Source Images & Formats'; Detail = 'Input directory and supported extensions (`.jpg`, `.png`, `.tiff`, `.heic`, `.webp`).' },
    @{ Field = 'Target Sizes & Formats'; Detail = 'Breakpoints (e.g., `480`, `960`, `1920` px wide), output formats (`webp`, `avif`, `jpeg`), and quality settings.' },
    @{ Field = 'Metadata & Color Policy'; Detail = 'Whether to strip all EXIF/GPS tags, preserve copyright/ICC profiles, and convert to sRGB.' },
    @{ Field = 'Watermark Spec (Optional)'; Detail = 'Logo PNG or text overlay, corner gravity (`southeast`), margin percentage, and opacity.' }
)
$Checklist = @(
    'Idempotent Sharp or ImageMagick v7 batch script with `--dry-run` and concurrency cap.',
    'Auto-orientation and sRGB normalization applied prior to resizing.',
    'EXIF/GPS PII stripped and verified with `exiftool` or metadata inspection.',
    'Summary report of generated variants, skipped upscales, and byte savings.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Batch Image Resizing, WebP/AVIF Conversion, and Watermarking'
            Category = 'Workflow Automation & Scripting'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
