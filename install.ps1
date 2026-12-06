<#
.SYNOPSIS
    Install the mcm-summary-sheet agent skill.

.DESCRIPTION
    Copies this skill into a skills directory that your agent scans.
    If -Target is omitted, the script picks the first existing directory
    among ~/.claude/skills, ~/.agents/skills (and a few other known names),
    falling back to ~/.agents/skills/mcm-summary-sheet.

    Two modes:
      1. Run from a cloned/downloaded repo:  .\install.ps1
      2. Run from anywhere (clones first):   irm <raw url>/install.ps1 | iex

.PARAMETER Target
    Destination skill folder. Defaults to an auto-detected skills directory.

.PARAMETER Repo
    Git URL used when the script is not running inside a checkout.

.PARAMETER Force
    Overwrite an existing installation without asking.
#>
[CmdletBinding()]
param(
    [string]$Target,
    [string]$Repo = "https://github.com/Rfheii/mcm-summary-sheet.git",
    [switch]$Force
)

$ErrorActionPreference = "Stop"
$SkillName = "mcm-summary-sheet"
$HomeDir = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }

function Get-SkillRootCandidates {
    $list = @()
    if ($env:CLAUDE_CONFIG_DIR) { $list += (Join-Path $env:CLAUDE_CONFIG_DIR "skills") }
    foreach ($name in @(".claude", ".agents", ".dsh", ".cursor", ".codex")) {
        $list += (Join-Path $HomeDir "$name\skills")
    }
    $list
}

if (-not $Target) {
    $root = $null
    foreach ($cand in Get-SkillRootCandidates) {
        if (Test-Path -LiteralPath $cand) { $root = $cand; break }
    }
    if (-not $root) { $root = Join-Path $HomeDir ".agents\skills" }
    $Target = Join-Path $root $SkillName
}
$Target = [IO.Path]::GetFullPath($Target)

Write-Host ""
Write-Host "  mcm-summary-sheet installer" -ForegroundColor Cyan
Write-Host "  target: $Target"
Write-Host ""

# --- locate source -----------------------------------------------------------
$source = $null
if ($PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "SKILL.md")) -and
    ($PSScriptRoot -ne $Target)) {
    $source = $PSScriptRoot
    Write-Host "  source: local folder ($source)"
}
else {
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
        throw "git is required for remote install. Install git, or download the ZIP and run .\install.ps1 inside it."
    }
    $source = Join-Path ([IO.Path]::GetTempPath()) ("$SkillName-" + [guid]::NewGuid().ToString("N"))
    Write-Host "  source: cloning $Repo"
    git clone --depth 1 --quiet $Repo $source
    if ($LASTEXITCODE -ne 0) { throw "git clone failed: $Repo" }
}

# --- guard existing install --------------------------------------------------
if (Test-Path $Target) {
    $hasSkill = Test-Path (Join-Path $Target "SKILL.md")
    if ($hasSkill -and -not $Force) {
        Write-Host "  ! already installed. Re-run with -Force to overwrite." -ForegroundColor Yellow
        return
    }
    if (-not $hasSkill) {
        throw "Refusing to delete $Target : it exists but does not look like a skill folder (no SKILL.md). Remove it manually or pick -Target."
    }
    Remove-Item -LiteralPath $Target -Recurse -Force
}

# --- copy --------------------------------------------------------------------
New-Item -ItemType Directory -Force -Path (Split-Path $Target) | Out-Null
New-Item -ItemType Directory -Force -Path $Target | Out-Null
Get-ChildItem -LiteralPath $source -Force | Where-Object { $_.Name -ne ".git" } |
    Copy-Item -Destination $Target -Recurse -Force

if ($source -ne $PSScriptRoot -and (Test-Path $source)) {
    Remove-Item -LiteralPath $source -Recurse -Force
}

if (-not (Test-Path (Join-Path $Target "SKILL.md"))) { throw "install failed: SKILL.md missing" }

# --- dependency hint ---------------------------------------------------------
Write-Host "  installed: $(Join-Path $Target 'SKILL.md')"
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    try {
        python -c "import docx, PIL" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  deps     : python-docx + Pillow OK"
        }
        else {
            Write-Host "  deps     : python-docx / Pillow not importable -> pip install -r `"$(Join-Path $Target 'requirements.txt')`"" -ForegroundColor Yellow
        }
    }
    catch {
        Write-Host "  deps     : missing -> pip install -r `"$(Join-Path $Target 'requirements.txt')`"" -ForegroundColor Yellow
    }
}
else {
    Write-Host "  deps     : python not found -> install Python 3.9+, then pip install -r requirements.txt" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "  Done. Open a NEW conversation and type  /$SkillName" -ForegroundColor Green
Write-Host "  (the / menu is cached per session, so a fresh chat is required)" -ForegroundColor DarkGray
Write-Host ""
