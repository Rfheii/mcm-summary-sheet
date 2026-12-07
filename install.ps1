<#
.SYNOPSIS
    Install the mcm-summary-sheet agent skill.

.DESCRIPTION
    Copies this skill into a skills directory that your agent scans.
    If -Target is omitted, the script picks the first existing directory
    among ~/.claude/skills, ~/.agents/skills and a few other known names,
    falling back to ~/.agents/skills/mcm-summary-sheet.

    Three modes:
      1. One-liner (no git needed):
         irm https://raw.githubusercontent.com/Rfheii/mcm-summary-sheet/main/install.ps1 | iex
      2. Run from a cloned/downloaded repo:  .\install.ps1
      3. Explicit target:                   .\install.ps1 -Target D:\skills\mcm-summary-sheet

    Re-running the one-liner overwrites the previous install, so it doubles
    as an updater.

.PARAMETER Target
    Destination skill folder. Defaults to an auto-detected skills directory.

.PARAMETER Repo
    Git URL used when the local folder is not available.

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

try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
}
catch { }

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

# --- resolve source ----------------------------------------------------------
$isLocal = $PSScriptRoot -and (Test-Path (Join-Path $PSScriptRoot "SKILL.md")) -and
           ($PSScriptRoot -ne $Target)
$tempRoot = $null
$tempZip = $null

if ($isLocal) {
    $source = $PSScriptRoot
    Write-Host "  source: local folder"
}
else {
    $tempRoot = Join-Path ([IO.Path]::GetTempPath()) ("$SkillName-" + [guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null

    if (Get-Command git -ErrorAction SilentlyContinue) {
        Write-Host "  source: cloning $Repo"
        git clone --depth 1 --quiet $Repo $tempRoot 2>$null
        if ($LASTEXITCODE -ne 0) { throw "git clone failed: $Repo" }
        $source = $tempRoot
    }
    else {
        $archive = ($Repo -replace '\.git$', '') -replace '^https://github\.com/', 'https://codeload.github.com/'
        $archive = "$archive/zip/refs/heads/main"
        $tempZip = "$tempRoot.zip"
        Write-Host "  source: downloading archive"
        if ($env:MCM_SKILL_ZIP) {
            # offline / testing hook: use a local archive instead of the network
            Copy-Item -LiteralPath $env:MCM_SKILL_ZIP -Destination $tempZip -Force
        }
        else {
            try {
                Invoke-WebRequest -Uri $archive -OutFile $tempZip -UseBasicParsing
            }
            catch {
                throw "download failed: $archive`n$($_.Exception.Message)"
            }
        }
        Expand-Archive -LiteralPath $tempZip -DestinationPath $tempRoot -Force
        $inner = Get-ChildItem -LiteralPath $tempRoot -Directory | Select-Object -First 1
        if ($inner) {
            $source = $inner.FullName
        }
        elseif (Test-Path (Join-Path $tempRoot "SKILL.md")) {
            $source = $tempRoot
        }
        else {
            throw "archive layout unexpected: SKILL.md not found"
        }
    }
}

# --- guard existing install --------------------------------------------------
if (Test-Path $Target) {
    $hasSkill = Test-Path (Join-Path $Target "SKILL.md")
    if (-not $hasSkill) {
        throw "Refusing to delete $Target : it exists but does not look like a skill folder (no SKILL.md). Remove it manually or pick -Target."
    }
    if (-not $Force -and $isLocal) {
        Write-Host "  ! already installed. Re-run with -Force to overwrite." -ForegroundColor Yellow
        return
    }
    Write-Host "  updating existing install"
    Remove-Item -LiteralPath $Target -Recurse -Force
}

# --- copy --------------------------------------------------------------------
New-Item -ItemType Directory -Force -Path (Split-Path $Target) | Out-Null
New-Item -ItemType Directory -Force -Path $Target | Out-Null
Get-ChildItem -LiteralPath $source -Force | Where-Object { $_.Name -ne ".git" } |
    Copy-Item -Destination $Target -Recurse -Force

if ($tempRoot -and (Test-Path $tempRoot)) { Remove-Item -LiteralPath $tempRoot -Recurse -Force }
if ($tempZip -and (Test-Path $tempZip)) { Remove-Item -LiteralPath $tempZip -Force }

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
