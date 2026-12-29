param(
    [Parameter(Mandatory=$true)]
    [string]$EpisodeDir,
    [string]$UrlsJson = ""
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing

if (-not [System.IO.Path]::IsPathRooted($EpisodeDir)) {
    $StudioRoot = Split-Path -Parent $PSScriptRoot
    $EpisodeDir = Join-Path $StudioRoot $EpisodeDir
}

$CandDir = Join-Path $EpisodeDir "frames_candidates"
$SheetDir = Join-Path $EpisodeDir "contact_sheets"
New-Item -ItemType Directory -Force -Path $CandDir, $SheetDir | Out-Null

if (-not $UrlsJson) {
    $UrlsJson = Join-Path $EpisodeDir "flow_image_urls.json"
}

if (Test-Path $UrlsJson) {
    $Items = Get-Content -Raw -Encoding UTF8 $UrlsJson | ConvertFrom-Json
    Write-Host "Downloading $($Items.Count) candidate images into $CandDir ..."
    foreach ($item in $Items) {
        $shot = $item.shot_id
        $idx  = $item.idx
        $url  = $item.url
        $dst  = Join-Path $CandDir "${shot}_${idx}.jpg"
        if (-not (Test-Path $dst) -or ((Get-Item $dst).Length -lt 1024)) {
            & curl.exe -sSL --retry 2 -o $dst $url
        }
    }
}

# Group all downloaded <shot>_<1..4>.jpg files by shot_id and render 2x2 labeled contact sheets
$Files = Get-ChildItem -Path $CandDir -Filter "*_*.jpg" | Sort-Object Name
$ShotGroups = @{}
foreach ($f in $Files) {
    if ($f.BaseName -match "^([0-9]+[a-z])_([1-4])$") {
        $s = $Matches[1]
        if (-not $ShotGroups.ContainsKey($s)) { $ShotGroups[$s] = @() }
        $ShotGroups[$s] += [PSCustomObject]@{ Idx = [int]$Matches[2]; Path = $f.FullName }
    }
}

$CellW = 640
$CellH = 360
$Font = New-Object System.Drawing.Font("Arial", 18, [System.Drawing.FontStyle]::Bold)
$BgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(215, 0, 0, 0))
$FgBrush = [System.Drawing.Brushes]::Yellow

foreach ($shot in ($ShotGroups.Keys | Sort-Object)) {
    $OutPath = Join-Path $SheetDir "sheet_${shot}.jpg"
    $Bmp = New-Object System.Drawing.Bitmap(($CellW * 2), ($CellH * 2))
    $Gfx = [System.Drawing.Graphics]::FromImage($Bmp)
    $Gfx.Clear([System.Drawing.Color]::Black)
    $Gfx.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic

    foreach ($entry in ($ShotGroups[$shot] | Sort-Object Idx)) {
        $zeroIdx = $entry.Idx - 1
        $col = $zeroIdx % 2
        $row = [math]::Floor($zeroIdx / 2)
        $x = $col * $CellW
        $y = $row * $CellH

        try {
            $img = [System.Drawing.Image]::FromFile($entry.Path)
            $Gfx.DrawImage($img, $x, $y, $CellW, $CellH)
            $img.Dispose()
        } catch {
            Write-Warning "Failed to load $($entry.Path): $_"
        }

        $label = "$shot #$($entry.Idx)"
        $Gfx.FillRectangle($BgBrush, ($x + 8), ($y + 8), 135, 34)
        $Gfx.DrawString($label, $Font, $FgBrush, ($x + 14), ($y + 10))
    }

    $Bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Jpeg)
    $Gfx.Dispose()
    $Bmp.Dispose()
}

$Font.Dispose()
$BgBrush.Dispose()
Write-Host "Rendered $($ShotGroups.Count) 2x2 contact sheets in $SheetDir"
