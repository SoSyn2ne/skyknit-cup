# Default: import, test and export without opening the game window.
# Only explicit -Step Capture,Benchmark,Compare,Tour runs graphical checks.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateRange(1,10)][int] $Stage,
    [ValidateSet('Import','Test','Export','Capture','Benchmark','Compare','Tour')]
    [string[]] $Step = @('Import','Test','Export'),
    [switch] $SkipImport
)

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$project = Join-Path $repo 'godot'
$engine = Join-Path $repo 'artifacts\godot48\Godot_v4.8-stable_win64.exe'
$templates = Join-Path $repo 'artifacts\godot48\templates'
$base = Join-Path $repo 'artifacts\grand-prix'
$out = Join-Path $base ('stage-{0:D2}' -f $Stage)
$win = Join-Path $out 'Windows'
$game = Join-Path $win 'DragonRace.exe'
$map = if ($Stage -eq 10) { '--lava' } else { '--eldorado' }
New-Item -ItemType Directory -Path $win -Force | Out-Null

function Invoke-RaceGodot {
    param([string] $Name, [string] $Binary, [string[]] $Options, [switch] $CheckLap)
    $log = Join-Path $out "$Name.log"
    Write-Host "Stage $Stage / $Name"
    # Explicit quoting also preserves the argument separator on Windows PowerShell.
    $argv = @('--log-file', $log) + $Options
    $quoted = ($argv | ForEach-Object { '"{0}"' -f $_ }) -join ' '
    $started = [datetime]::UtcNow
    $process = Start-Process -FilePath $Binary -WorkingDirectory $win -ArgumentList $quoted `
        -WindowStyle Hidden -PassThru
    if ('--headless' -in $Options -and !$process.HasExited) {
        try { $process.PriorityClass = 'BelowNormal' } catch [InvalidOperationException] {}
    }
    $process.WaitForExit()
    if (!(Test-Path -LiteralPath $log) -or (Get-Item -LiteralPath $log).LastWriteTimeUtc -lt $started) {
        throw "$Name failed to create $log (exit $($process.ExitCode))"
    }
    $lines = Get-Content -Encoding UTF8 -LiteralPath $log
    $failures = $lines -match '(SCRIPT ERROR|ERROR|FATAL):'
    if ($process.ExitCode -ne 0 -or $failures -or ($CheckLap -and !($lines -match '\bCOMPLETE\b'))) {
        $failures | Select-Object -First 8 | Write-Host
        $lines | Select-Object -Last 8 | Write-Host
        throw "$Name failed (exit $($process.ExitCode)). See $log"
    }
    if ($CheckLap) { $lines | Select-Object -Last 4 | Write-Host }
}

if ('Import' -in $Step -and !$SkipImport) {
    Invoke-RaceGodot import $engine @('--headless', '--path', $project, '--import')
    # Godogen's GDScript gate. A parser error can leave the main scene running.
    foreach ($script in 'flight','airflow','race_fx','course','route','landscape','hall','hud','highlands','ruins','district',
                          'cinder/path','cinder/kingdom','cinder/basalt','cinder/vents','cinder/foundry','tests/profile','tests/harbor_take') {
        $logName = 'check-' + (Split-Path -Leaf $script)
        Invoke-RaceGodot $logName $engine @('--headless','--path',$project,'--check-only','--script',"$script.gd")
    }
}
if ('Test' -in $Step) {
    foreach ($script in 'course_test','records_test','controls_test','speed_test','grand_prix','lava_course_test','lava_flight_test') {
        $frames = if ($script -eq 'grand_prix') { '4000' } else { '180' }
        # Let the audio mixer release playback on real time before exiting.
        $pacing = if ($script -eq 'grand_prix') { '--fixed-fps' } else { '--max-fps' }
        Invoke-RaceGodot $script $engine @('--headless','--path',$project,$pacing,'60',
            '--quit-after',$frames,'--script',"tests/$script.gd",'--',$out)
        $log = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $out "$script.log")
        if ($log -notmatch '(?m)^(PASS |GRAND PRIX true)' -or $log -match 'GRAND PRIX false') {
            throw "No successful headless result for $script"
        }
    }
}
if ('Export' -in $Step) {
    $pack = Join-Path $win 'DragonRace.pck'
    $since = [datetime]::UtcNow
    Invoke-RaceGodot export $engine @('--headless','--path',$project,'--export-pack','Windows Desktop',$pack)
    $product = Get-Item -LiteralPath $pack
    if (!$product.Length -or $product.LastWriteTimeUtc -lt $since) { throw "No fresh PCK: $pack" }
    Copy-Item -LiteralPath (Join-Path $templates 'windows_release_x86_64.exe') -Destination $game -Force
    Copy-Item -LiteralPath (Join-Path $project 'README.md') -Destination (Join-Path $win 'README-ko.md') -Force
    foreach ($license in 'GODOT-LICENSE.txt','GODOT-COPYRIGHT.txt') {
        Copy-Item -LiteralPath (Join-Path $templates $license) -Destination $win -Force
    }
}
foreach ($mode in 'capture','benchmark') {
    if ($mode -notin $Step) { continue }
    $since = [datetime]::UtcNow
    Invoke-RaceGodot $mode $game @('--resolution','1920x1080','--disable-vsync','--quit-after','3200',
        '--',"--$mode",$out,$map) -CheckLap
    if ($mode -eq 'capture') {
        foreach ($index in 1..9) {
            $image = Get-Item -LiteralPath (Join-Path $out ('{0:D2}.png' -f $index))
            if (!$image.Length -or $image.LastWriteTimeUtc -lt $since) { throw "No fresh capture: $image" }
        }
    }
}
if ('Compare' -in $Step) {
    # Stage 10 uses the original Lava Kingdom concept from the web game.
    $shots = @{1=@(3); 2=@(3,4); 3=@(5,6); 4=@(7,8); 5=@(1,9); 6=@(2,4,5,8); 7=@(0,1,2,3); 8=@(5,'05-crest',6,'07-entry',7,8); 9=@(1,2,'05-crest',6,'08-canal')}
    $previous = Join-Path $base ('stage-{0:D2}' -f ($Stage-1))
    if ($Stage -eq 10) { $shots[10] = @(0,1) }
    $inputs = @()
    $filters = @()
    $rows = ''
    $row = 0
    foreach ($index in $shots[$Stage]) {
        $shot = '{0:D2}.png' -f $index
        $before = if ($Stage -eq 1) { Join-Path $repo 'artifacts\palace-evidence\flight-205.png' }
                  elseif ($Stage -eq 10) { Join-Path $repo @('artifacts\regions\ash-1280-ready.jpg','artifacts\regions\ash-1280-fly.jpg')[$index] }
                  else { Join-Path $previous $shot }
        $inputs += @('-i', $before, '-i', (Join-Path $out $shot))
        $filters += "[$($row*2):v]scale=960:540,setsar=1[left$row]"
        $filters += "[$($row*2+1):v]scale=960:540,setsar=1[right$row]"
        $filters += "[left$row][right$row]hstack=inputs=2[pair$row]"
        $rows += "[pair$row]"
        $row++
    }
    if ($row -gt 1) { $filters += "${rows}vstack=inputs=$row[result]" } else { $filters += '[pair0]null[result]' }
    & ffmpeg -hide_banner -loglevel error -y @inputs -filter_complex ($filters -join ';') `
        -map '[result]' -frames:v 1 -update 1 (Join-Path $out 'comparison.png')
    if ($LASTEXITCODE -ne 0) { throw "Comparison failed for $out" }
}
if ('Tour' -in $Step) {
    $fps = 20
    Invoke-RaceGodot tour $engine @('--path',$project,'--single-threaded-scene','--audio-driver','Dummy',
        '--resolution','960x540','--fixed-fps',"$fps",'--disable-vsync','--quit-after','3200',
        '--script','tests/record_tour.gd','--','--tour',$out,$map) -CheckLap
    $tour = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $out 'tour.log')
    if ($tour -notmatch '(?m)^FRAME_DIR (frames-\d+-\d+)') { throw 'Missing recording directory' }
    $frames = Join-Path $out $Matches[1]
    $cue = if ($tour -match '(?m)^MUSIC_FRAME (\d+)') { [int]$Matches[1] } else { 1 }
    $delay = (($cue - 1) / $fps).ToString([cultureinfo]::InvariantCulture)
    $movie = Join-Path $out 'race.mp4'
    $song = if ($Stage -eq 10) { 'art\cinder\fireflight.ogg' } else { 'art\sunrise.ogg' }
    & ffmpeg -hide_banner -loglevel error -y -framerate $fps -start_number 1 -i (Join-Path $frames 'race-%04d.jpg') `
        -itsoffset $delay -stream_loop -1 -i (Join-Path $project $song) `
        -c:v libx264 -threads 4 -pix_fmt yuv420p -preset veryfast -crf 17 -c:a aac -b:a 192k `
        -af volume=-16dB -shortest -movflags +faststart $movie
    if ($LASTEXITCODE -ne 0) { throw "Movie encoding failed for $movie" }
    & ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration,nb_frames $movie
    if ($LASTEXITCODE -ne 0) { throw "Movie validation failed for $movie" }
}
