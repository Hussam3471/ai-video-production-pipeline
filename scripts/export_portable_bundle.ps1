param(
    [string]$OutZip = ""
)

$ErrorActionPreference = "Stop"
$StudioRoot = Split-Path -Parent $PSScriptRoot
if (-not $OutZip) {
    $Desktop = [Environment]::GetFolderPath("Desktop")
    $OutZip  = Join-Path $Desktop "flow-science-studio-portable.zip"
}

$CleanTemp = (Get-Item -LiteralPath ([System.IO.Path]::GetTempPath())).FullName.TrimEnd('\')
$TempStage = Join-Path $CleanTemp "flow_studio_pkg_$(Get-Random)"
$PkgRoot   = Join-Path $TempStage "flow-science-studio"
New-Item -ItemType Directory -Force -Path $PkgRoot | Out-Null

# Copy clean studio folders/files (excluding local episodes, local_env.json, and __pycache__)
$IncludeItems = @(
    ".agents",
    "assets",
    "config",
    "docs",
    "scripts",
    "AGENTS.md",
    "README.md",
    "LICENSE",
    "Launch_FlowScienceStudio.bat",
    "OPEN_CLEAN_CHROME.bat",
    "setup_laptop.ps1",
    "SETUP_LAPTOP.bat"
)

foreach ($rel in $IncludeItems) {
    $src = Join-Path $StudioRoot $rel
    $dst = Join-Path $PkgRoot $rel
    if (Test-Path -LiteralPath $src) {
        Copy-Item -LiteralPath $src -Destination $dst -Recurse -Force
    }
}

# Remove machine-specific artifacts inside staging copy
$LocalEnvStage = Join-Path $PkgRoot "config\local_env.json"
if ([System.IO.File]::Exists($LocalEnvStage)) {
    [System.IO.File]::Delete($LocalEnvStage)
}
Get-ChildItem -LiteralPath $PkgRoot -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
    ForEach-Object { [System.IO.Directory]::Delete($_.FullName, $true) }

# Create clean empty episodes folder
$EpDir = Join-Path $PkgRoot "episodes"
New-Item -ItemType Directory -Force -Path $EpDir | Out-Null
[System.IO.File]::WriteAllText((Join-Path $EpDir ".gitkeep"), "")

if ([System.IO.File]::Exists($OutZip)) {
    [System.IO.File]::Delete($OutZip)
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($TempStage, $OutZip, [System.IO.Compression.CompressionLevel]::Optimal, $false)
[System.IO.Directory]::Delete($TempStage, $true)

$SizeMB = [math]::Round((Get-Item -LiteralPath $OutZip).Length / 1MB, 2)
Write-Host "Portable Studio ZIP exported -> $OutZip ($SizeMB MB)"
