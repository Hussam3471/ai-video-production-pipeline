param(
    [switch]$SkipWingetInstall,
    [switch]$NoLaunchBrowser
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$StudioRoot  = Split-Path -Parent $MyInvocation.MyCommand.Path
$ConfigDir   = Join-Path $StudioRoot "config"
$EpisodesDir = Join-Path $StudioRoot "episodes"
New-Item -ItemType Directory -Force -Path $ConfigDir, $EpisodesDir | Out-Null

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Flow Science Studio (v4 — 1080p Zero-Error) — Auto-Installer" -ForegroundColor Cyan
Write-Host "  Laptop Name : $env:COMPUTERNAME" -ForegroundColor Cyan
Write-Host "  Studio Root : $StudioRoot" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

function Refresh-SessionPath {
    $machinePath = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath    = [System.Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path    = "$userPath;$machinePath"
}

function Find-RealPython {
    $pyCmd = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($pyCmd) {
        try {
            $resolved = (& $pyCmd.Source -3 -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1).Trim()
            if ($resolved -and (Test-Path $resolved) -and ($resolved -notmatch "WindowsApps")) {
                return $resolved
            }
        } catch {}
    }

    $candidates = @(
        "$env:LOCALAPPDATA\Python\bin\python3.exe",
        "$env:LOCALAPPDATA\Python\bin\python.exe"
    )
    if (Test-Path "$env:LOCALAPPDATA\Programs\Python") {
        $candidates += Get-ChildItem "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe" -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending | Select-Object -ExpandProperty FullName
    }
    $candidates += Get-ChildItem "C:\Python3*\python.exe" -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -ExpandProperty FullName

    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) {
            try {
                $ver = (& $c -c "import sys; print(sys.version_info[0])" 2>$null | Select-Object -First 1).Trim()
                if ($ver -eq "3") { return $c }
            } catch {}
        }
    }

    $pathPy = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($pathPy -and ($pathPy.Source -notmatch "WindowsApps") -and (Test-Path $pathPy.Source)) {
        try {
            $ver = (& $pathPy.Source -c "import sys; print(sys.version_info[0])" 2>$null | Select-Object -First 1).Trim()
            if ($ver -eq "3") { return $pathPy.Source }
        } catch {}
    }
    return $null
}

function Find-NodeExe {
    $candidates = @(
        (Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
        "C:\Program Files\nodejs\node.exe",
        "$env:LOCALAPPDATA\Programs\nodejs\node.exe"
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) { return $c }
    }
    return $null
}

function Find-FfmpegExe {
    $candidates = @(
        (Get-Command ffmpeg.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue),
        "$env:LOCALAPPDATA\Microsoft\WinGet\Links\ffmpeg.exe",
        "C:\ProgramData\chocolatey\bin\ffmpeg.exe",
        "C:\ffmpeg\bin\ffmpeg.exe"
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) { return $c }
    }
    $wingetPkgs = "$env:LOCALAPPDATA\Microsoft\WinGet\Packages"
    if (Test-Path $wingetPkgs) {
        $found = Get-ChildItem -Path $wingetPkgs -Filter "ffmpeg.exe" -Recurse -ErrorAction SilentlyContinue |
            Select-Object -First 1 -ExpandProperty FullName
        if ($found) { return $found }
    }
    return $null
}

function Find-ChromeExe {
    $candidates = @(
        "C:\Program Files\Google\Chrome\Application\chrome.exe",
        "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) { return $c }
    }
    return $null
}

# --- Step 1: Python 3 ---
Write-Host "`n[1/6] Checking Python 3..." -ForegroundColor Yellow
$PythonBin = Find-RealPython
if (-not $PythonBin -and -not $SkipWingetInstall) {
    Write-Host "  Installing Python 3.12 via winget..." -ForegroundColor Cyan
    & winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    Refresh-SessionPath
    $PythonBin = Find-RealPython
}
if (-not $PythonBin) {
    throw "Python 3 not found! Please install Python 3.12 ('winget install Python.Python.3.12') and re-run."
}
Write-Host "  OK -> $PythonBin" -ForegroundColor Green

# --- Step 2: Node.js ---
Write-Host "`n[2/6] Checking Node.js..." -ForegroundColor Yellow
$NodeBin = Find-NodeExe
if (-not $NodeBin -and -not $SkipWingetInstall) {
    Write-Host "  Installing Node.js LTS via winget..." -ForegroundColor Cyan
    & winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements
    Refresh-SessionPath
    $NodeBin = Find-NodeExe
}
if (-not $NodeBin) {
    throw "Node.js not found! Please install Node.js LTS ('winget install OpenJS.NodeJS.LTS') and re-run."
}
$NodeDir = Split-Path -Parent $NodeBin
$NpmCmd  = Join-Path $NodeDir "npm.cmd"
if (-not (Test-Path $NpmCmd)) {
    $NpmCmd = (Get-Command npm.cmd -ErrorAction Stop).Source
}
Write-Host "  OK -> $NodeBin" -ForegroundColor Green

# --- Step 3: FFmpeg ---
Write-Host "`n[3/6] Checking FFmpeg..." -ForegroundColor Yellow
$FfmpegBin = Find-FfmpegExe
if (-not $FfmpegBin -and -not $SkipWingetInstall) {
    Write-Host "  Installing FFmpeg via winget..." -ForegroundColor Cyan
    & winget install -e --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements
    Refresh-SessionPath
    $FfmpegBin = Find-FfmpegExe
}
if (-not $FfmpegBin) {
    throw "FFmpeg not found! Please install FFmpeg ('winget install Gyan.FFmpeg') and re-run."
}
Write-Host "  OK -> $FfmpegBin" -ForegroundColor Green

# --- Step 4: Google Chrome ---
Write-Host "`n[4/6] Checking Google Chrome..." -ForegroundColor Yellow
$ChromeBin = Find-ChromeExe
if (-not $ChromeBin -and -not $SkipWingetInstall) {
    Write-Host "  Installing Google Chrome via winget..." -ForegroundColor Cyan
    & winget install -e --id Google.Chrome --accept-package-agreements --accept-source-agreements
    $ChromeBin = Find-ChromeExe
}
if (-not $ChromeBin) {
    throw "Google Chrome not found! Please install Google Chrome and re-run."
}
Write-Host "  OK -> $ChromeBin" -ForegroundColor Green

# --- Step 5: Chrome DevTools MCP Server (Bound to Clean Port 9333) ---
Write-Host "`n[5/6] Configuring Chrome DevTools MCP (Clean Extension-Free Port 9333)..." -ForegroundColor Yellow
$NpmGlobalRoot = (& $NpmCmd root -g | Select-Object -First 1).Trim()
$McpPkgDir     = Join-Path $NpmGlobalRoot "chrome-devtools-mcp"

if (-not (Test-Path (Join-Path $McpPkgDir "package.json"))) {
    Write-Host "  Installing chrome-devtools-mcp@1.13.0 globally via npm..." -ForegroundColor Cyan
    & $NpmCmd install -g chrome-devtools-mcp@1.13.0
}

$PkgJson = Get-Content -Raw -Encoding UTF8 (Join-Path $McpPkgDir "package.json") | ConvertFrom-Json
$RelBin  = $null
if ($PkgJson.bin -is [string]) {
    $RelBin = $PkgJson.bin
} elseif ($PkgJson.bin."chrome-devtools-mcp") {
    $RelBin = $PkgJson.bin."chrome-devtools-mcp"
} else {
    $RelBin = "out/Default/gen/src/bin/chrome-devtools-mcp.js"
}
$McpJsPath = [System.IO.Path]::GetFullPath((Join-Path $McpPkgDir $RelBin))
if (-not (Test-Path $McpJsPath)) {
    throw "chrome-devtools-mcp entrypoint not found at $McpJsPath"
}

$PluginDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\chrome-devtools-plugin"
New-Item -ItemType Directory -Force -Path $PluginDir | Out-Null

$PluginManifestPath = Join-Path $PluginDir "plugin.json"
if (-not (Test-Path $PluginManifestPath)) {
    $PluginManifest = @{
        name        = "chrome-devtools-plugin"
        displayName = "Chrome DevTools"
        version     = "1.10.1"
        description = "Reliable automation, in-depth debugging, and performance analysis in Chrome using Chrome DevTools and Puppeteer"
        repository  = "https://github.com/ChromeDevTools/chrome-devtools-mcp"
        license     = "Apache-2.0"
    }
    $PluginManifest | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 $PluginManifestPath
}

$CleanTemp = (Get-Item -LiteralPath ([System.IO.Path]::GetTempPath())).FullName.TrimEnd('\')
$LogPath   = Join-Path $CleanTemp "chrome-devtools-mcp-$($env:COMPUTERNAME).log"
$McpConfig = @{
    mcpServers = @{
        "chrome-devtools" = @{
            command = $NodeBin
            args    = @(
                $McpJsPath,
                "--browserUrl=http://127.0.0.1:9333",
                "--allow-unrestricted-paths",
                "--no-usage-statistics",
                "--logFile",
                $LogPath
            )
        }
    }
}
$McpConfigPath = Join-Path $PluginDir "mcp_config.json"
if (Test-Path $McpConfigPath) {
    # Never silently clobber an existing Chrome DevTools MCP configuration.
    $BackupPath = "$McpConfigPath.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    Copy-Item -LiteralPath $McpConfigPath -Destination $BackupPath -Force
    Write-Host "  Existing MCP config backed up -> $BackupPath" -ForegroundColor DarkYellow
}
$McpConfig | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $McpConfigPath
Write-Host "  OK -> $McpConfigPath (Port 9333 — Zero Extensions Mode)" -ForegroundColor Green

# --- Step 6: Save config/local_env.json, Health Check, & Auto-Open Clean Chrome ---
Write-Host "`n[6/6] Saving config/local_env.json & running Studio Health Check..." -ForegroundColor Yellow
$LocalEnv = @{
    laptop_name    = $env:COMPUTERNAME
    studio_root    = $StudioRoot
    python_bin     = $PythonBin
    ffmpeg_bin     = $FfmpegBin
    node_bin       = $NodeBin
    chrome_bin     = $ChromeBin
    chrome_cdp_url = "http://127.0.0.1:9333"
    chrome_mcp_js  = $McpJsPath
    configured_at  = (Get-Date).ToString("o")
}
$LocalEnvPath = Join-Path $ConfigDir "local_env.json"
$LocalEnv | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 $LocalEnvPath

& $PythonBin (Join-Path $StudioRoot "scripts\verify_studio_health.py")
if ($LASTEXITCODE -ne 0) {
    throw "Studio health verification reported errors!"
}

if (-not $NoLaunchBrowser) {
    Write-Host "`nLaunching Clean Extension-Free Studio Chrome on Port 9333..." -ForegroundColor Cyan
    & $PythonBin (Join-Path $StudioRoot "scripts\ensure_clean_chrome.py")
}

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  READY! Laptop [$env:COMPUTERNAME] is 100% configured." -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "Final 2 one-time steps on this laptop:" -ForegroundColor White
Write-Host "  1. In the clean Studio Chrome window that just opened (zero extensions), sign in to your Google Flow account once at https://flow.google.com"
Write-Host "  2. In Antigravity: File -> Open Folder -> select '$StudioRoot', reload window once, and paste any episode scenario (it will auto-open Clean Chrome whenever needed)!"
