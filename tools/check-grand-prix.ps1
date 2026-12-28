param(
    [ValidateRange(1,10)][int] $Through = 8,
    [ValidateRange(1,10)][int] $From = 1
)
$ErrorActionPreference = 'Stop'
if ($From -gt $Through) { throw 'From must be at or before Through' }
Add-Type -AssemblyName System.Drawing
$base = Join-Path (Split-Path -Parent $PSScriptRoot) 'artifacts/grand-prix'
$summary = foreach ($stage in $From..$Through) {
    $out = Join-Path $base ('stage-{0:D2}' -f $stage)
    foreach ($file in 'Windows/DragonRace.exe','Windows/DragonRace.pck','Windows/GODOT-LICENSE.txt',
              'Windows/GODOT-COPYRIGHT.txt','comparison.png','benchmark.json','race.mp4') {
        if ((Get-Item -LiteralPath (Join-Path $out $file)).Length -le 0) { throw "Missing $out/$file" }
    }
    $tourFrames = 0
    $tourSeconds = 0
    foreach ($mode in 'capture','benchmark','tour') {
        $log = Get-Content -Raw -Encoding UTF8 (Join-Path $out "$mode.log")
        if ($log -match 'ERROR:|FATAL:') {throw "$mode failed in $out"}
        # A boosted replay can finish earlier than the separate benchmark.
        if ($mode -eq 'tour' -and $log -match '(?m)^PASS movie shots=(\d+) lap=([\d.]+) recoveries=0 gates=18\s*$') {
            $tourFrames = [int]$Matches[1]
            $tourSeconds = [double]$Matches[2]
            if ($tourFrames -le 0 -or $tourSeconds -le 0) {throw "Empty tour in $out"}
        } elseif ($log -notmatch "COMPLETE --$mode .*recoveries=0\b") {throw "$mode failed in $out"}
    }
    $stats = Get-Content -Raw -Encoding UTF8 (Join-Path $out 'benchmark.json') | ConvertFrom-Json
    if ($stats.sections.Count -ne 9 -or $stats.elapsed -lt 80 -or $stats.elapsed -gt 110 -or
        $stats.resolution -ne '(1920, 1080)' -or $stats.recoveries -ne 0) {throw "Invalid run in $out"}
    foreach ($section in $stats.sections) {
        if ($section.frames -lt 1 -or $section.viewport_gpu_ms -le 0 -or $section.viewport_cpu_ms -le 0) {throw "Missing timings in $out"}
    }
    $hashes = foreach ($i in 0..10) {
        $png = Join-Path $out ('{0:D2}.png' -f $i)
        $image = [Drawing.Image]::FromFile($png)
        try {
            if ($image.Width -ne 1920 -or $image.Height -ne 1080) {throw "Unexpected resolution $png"}
            $colors = [Collections.Generic.HashSet[int]]::new()
            for ($x=50; $x -lt 1900; $x+=80) {
                for ($y=60; $y -lt 1060; $y+=80) {
                    [void] $colors.Add($image.GetPixel($x,$y).ToArgb())
                }
            }
            if ($colors.Count -lt 50) {throw "Blank frame $png"}
        } finally { $image.Dispose() }
        (Get-FileHash -LiteralPath $png).Hash
    }
    if (($hashes | Sort-Object -Unique).Count -ne 11) {throw "Duplicate frames in $out"}
    $video = & ffprobe -v error -show_entries stream=codec_type,width,height,duration,nb_frames -of json (Join-Path $out 'race.mp4') | ConvertFrom-Json
    if (!$tourSeconds) { $tourSeconds = $stats.elapsed }
    if ($tourFrames -and $tourFrames -ne [int]$video.streams[0].nb_frames) {throw "Lost video frames in $out"}
    if ([double]$video.streams[0].duration -lt $tourSeconds -or $video.streams[1].codec_type -ne 'audio') {throw "Incomplete video in $out"}
    [pscustomobject]@{stage=$stage; seconds=[math]::Round($stats.elapsed,2); fps=[math]::Round($stats.overall.fps,1)
        mean_ms=[math]::Round($stats.overall.avg_ms,2); p95_ms=[math]::Round($stats.overall.p95_ms,2)
        first_draw_ms=[math]::Round($stats.first_draw_ms); video_frames=$video.streams[0].nb_frames}
}
$csv = if ($From -eq 1) { 'results.csv' } else { "results-$From-$Through.csv" }
$summary | Export-Csv -NoTypeInformation -LiteralPath (Join-Path $base $csv)
$summary | Format-Table -AutoSize
