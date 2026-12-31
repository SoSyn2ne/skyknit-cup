# All engine launches in this script are headless and use private saves.
# For a visible 3D viewport use world_tour_render.py on its private desktop only.
[CmdletBinding()]
param(
    [ValidateSet('Import','Check','Test','Flight','Export','Zip')]
    [string[]] $Step = @('Import','Check','Test','Flight','Export','Zip'),
    [ValidateSet('eldorado','lava','frost','fjord','forest','falls','dunes','meadow','lantern','whale','coral','clockwork')]
    [string[]] $Course
)
$ErrorActionPreference = 'Stop'
$allCourses = $MyInvocation.MyCommand.Parameters['Course'].Attributes.ValidValues
if (!$PSBoundParameters.ContainsKey('Course')) { $Course = $allCourses }
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$proj = Join-Path $repo 'godot'
$engine = Join-Path $repo 'artifacts\godot48\Godot_v4.8-stable_win64.exe'
$templates = Join-Path $repo 'artifacts\godot48\templates'
$out = Join-Path $repo 'artifacts\grand-prix\world-tour'
$logs = Join-Path $out 'tests'
$windows = Join-Path $out 'Windows'
$zip = Join-Path $out 'DragonRace-WorldTour-Windows-x64.zip'
$pack = Join-Path $windows 'DragonRace.pck'
$private = Join-Path $out 'private'
$tmp = Join-Path $out 'tmp'
foreach ($dir in $out,$logs,$windows,$private,$tmp) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
}

function Invoke-TourEngine([string] $Name, [string[]] $Options) {
    $log = Join-Path $logs ($Name+'.log')
    $cmd = @('--headless','--audio-driver','Dummy','--single-threaded-scene','--log-file',$log,'--path',$proj) + $Options
    $quoted = $cmd | ForEach-Object { '"'+$_+'"' }
    $process = Start-Process -FilePath $engine -WorkingDirectory $proj -ArgumentList $quoted -WindowStyle Hidden -PassThru
    if (!$process.HasExited) { try { $process.PriorityClass = 'BelowNormal' } catch {} }
    if (!$process.WaitForExit(240000)) {
        $process.Kill()
        throw "$Name timed out"
    }
    $data = Get-Content -LiteralPath $log -Encoding UTF8
    if ($process.ExitCode -ne 0 -or ($data -match 'ERROR:|FAILED|WARNING:|Assertion failed')) {
        $data | Select-Object -First 14
        throw "Godot failed ($Name) $log"
    }
    if ($Options -contains '--script' -and !($Options -contains '--check-only') -and
            !($data -match '^(PASS |GRAND PRIX true)')) { throw "No success marker in $log" }
    Write-Output "PASS $Name"
}

function Invoke-TourTest([string] $Test, [string] $Id='') {
    $name = $Test
    $pacing = @('--max-fps','60')
    if ($Test -eq 'grand_prix') { $pacing = @('--fixed-fps','60') }
    $params = $pacing + @('--quit-after','4000','--script',"res://tests/$Test.gd",'--',$logs)
    if ($Id) {
        $params += $Id
        $name += '-'+$Id
    }
    Invoke-TourEngine $name $params
}

$settings = @{}
foreach ($variable in 'APPDATA','LOCALAPPDATA','TEMP','TMP') {
    $settings[$variable] = [Environment]::GetEnvironmentVariable($variable)
}
try {
    $env:APPDATA = $private
    $env:LOCALAPPDATA = $private
    $env:TEMP = $tmp
    $env:TMP = $tmp
    if ('Import' -in $Step) { Invoke-TourEngine 'import' @('--import') }
    if ('Check' -in $Step) {
        foreach ($script in 'flight','hud','lap_probe','tour/guardian','tour/drift','tour/objectives','tour/replay','tour/pace','tour/profile',
            'tour/flight_audio','tour/sound_locations','tour/gamepad','tour/touch','tour/touch_hud','tour/stream','tour/victory','tour/storage','regions/whale/firmament','regions/realm','tests/media','tests/profile','tests/tour_journey') {
            Invoke-TourEngine ('check-'+$script.Replace('/','_')) @('--check-only','--script',"res://$script.gd")
        }
        Invoke-TourEngine 'check-take' @('--check-only','--script',(Join-Path $PSScriptRoot 'tour_take.gd'))
        foreach ($id in $Course) {
            if ($id -in 'eldorado','lava') { continue }
            Invoke-TourEngine ("check-world-"+$id) @('--check-only','--script',"res://regions/$id/world.gd")
        }
    }
    if ('Test' -in $Step) {
        foreach ($t in 'catalog_test','course_test','records_test','controls_test','speed_test','drift_test','drift_input_test','drift_lap_test','lava_course_test',
            'lava_flight_test','guardians_test','fjord_moorings','forest_test','forest_garden_test','falls_test','dunes_test','meadow_test','lantern_test','whale_test','wind_cues_test','tour_times_test','tour_profile_test','tour_replay_test','pace_test',
            'save_recovery_test','player_cues_test','gamepad_test','touch_test','flight_audio_test','audio_bus_test','objectives_test','course_data','capture_test','victory_test','frost_clearance_test','lane_test','pace_targets','tour_controls_test','grand_prix') {
            Invoke-TourTest $t
        }
        Invoke-TourTest 'coral_test'
        Invoke-TourTest 'clockwork_test'
    }
    if ('Flight' -in $Step) {
        foreach ($id in $Course) {
            Invoke-TourTest 'circuit_test' $id
            Invoke-TourTest 'region_test' $id
            if ($id -notin 'eldorado','lava') {
                Invoke-TourTest 'clearance_test' $id
                Invoke-TourTest 'mesh_sight' $id
            }
        }
        if ($Course.Count -eq $allCourses.Count -and ($Course | Sort-Object -Unique).Count -eq $allCourses.Count) {
            foreach ($part in @('restart','continuous')) {
                $tag = $part+'_'+[guid]::NewGuid().ToString('N').Substring(0,8)
                $stages = if ($part -eq 'restart') { 'first','midpoint','resume','verify' } else { 'continuous','verify' }
                foreach ($stage in $stages) {
                    Invoke-TourEngine ("tour_journey-$stage-$tag") @('--max-fps','60','--quit-after','4100','--script',
                        'res://tests/tour_journey.gd','--',$logs,$stage,$tag)
                }
            }
        }
    }
    if ('Export' -in $Step) {
        $since = [DateTime]::UtcNow.AddSeconds(-1)
        Invoke-TourEngine 'export' @('--export-pack','Windows Desktop',$pack)
        $result = Get-Item -LiteralPath $pack
        if (!$result.Length -or $result.LastWriteTimeUtc -lt $since) { throw 'Export was not refreshed' }
        # An existing running copy may lock the engine. A byte-identical
        # template needs no replacement when only the game pack changed.
        $template = Join-Path $templates 'windows_release_x86_64.exe'
        $executable = Join-Path $windows 'DragonRace.exe'
        if (!(Test-Path -LiteralPath $executable) -or (Get-FileHash -LiteralPath $executable).Hash -ne (Get-FileHash -LiteralPath $template).Hash) {
            Copy-Item -LiteralPath $template -Destination $executable -Force
        }
        Copy-Item -LiteralPath (Join-Path $proj 'README.md') -Destination (Join-Path $windows 'README-ko.md') -Force
        foreach ($license in 'GODOT-LICENSE.txt','GODOT-COPYRIGHT.txt') {
            Copy-Item -LiteralPath (Join-Path $templates $license) -Destination $windows -Force
        }
    }
    if ('Zip' -in $Step) {
        $files = 'DragonRace.exe','DragonRace.pck','README-ko.md','GODOT-LICENSE.txt','GODOT-COPYRIGHT.txt'
        $paths = $files | ForEach-Object { Join-Path $windows $_ }
        Compress-Archive -LiteralPath $paths -DestinationPath $zip -Force -CompressionLevel Optimal
        $proof = Join-Path $out ('unpacked-'+[guid]::NewGuid().ToString('N').Substring(0,10))
        Expand-Archive -LiteralPath $zip -DestinationPath $proof
        if ((Get-ChildItem -LiteralPath $proof).Count -ne $files.Count) { throw 'Unexpected package contents' }
        foreach ($file in $files) {
            $a = Get-FileHash -LiteralPath (Join-Path $windows $file)
            $b = Get-FileHash -LiteralPath (Join-Path $proof $file)
            if ($a.Hash -ne $b.Hash) { throw "ZIP mismatch $file" }
        }
        [IO.File]::WriteAllText((Join-Path $logs 'unpacked.txt'),(Split-Path $proof -Leaf))
        Get-FileHash -LiteralPath $zip
        Write-Output "PASS verified independent ZIP directory $proof"
    }
} finally {
    foreach ($variable in $settings.Keys) {
        [Environment]::SetEnvironmentVariable($variable,$settings[$variable])
    }
}
