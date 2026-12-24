param(
    [string]$Source = 'artifacts/golden-hour/material-maker/material-maker-1.8',
    [string]$Engine = 'artifacts/godot48/Godot_v4.8-stable_win64_console.exe'
)

# Run from the repository root. Source must be a disposable Material Maker 1.8 checkout.
$ErrorActionPreference = 'Stop'
$Source = (Resolve-Path -LiteralPath $Source).Path
$Engine = (Resolve-Path -LiteralPath $Engine).Path
$graph = Join-Path $PSScriptRoot 'wind.ptex'
$dest = (New-Item -Force -ItemType Directory 'artifacts/golden-hour/material-maker').FullName
$output = (New-Item -Force -ItemType Directory (Join-Path $dest 'output')).FullName

# The optional Steam service is unused during command-line baking.
$steam = Join-Path $Source 'material_maker/steam.gd'
$original = [IO.File]::ReadAllText($steam)
$guarded = $original.Replace('if not Engine.has_singleton("Steam"):','if "--export-material" in OS.get_cmdline_args() or not Engine.has_singleton("Steam"):')
try {
    if ($original -ne $guarded) { [IO.File]::WriteAllText($steam, $guarded) }
    if (!(Test-Path (Join-Path $Source '.godot/global_script_class_cache.cfg'))) {
        & $Engine --headless --path $Source --import
        if ($LASTEXITCODE) { throw 'Material Maker import failed' }
    }
    $start = [DateTime]::UtcNow
    & $Engine --path $Source --quit-after 180 --export-material --size 1024 --target Blender -o $output $graph
    if ($LASTEXITCODE) { throw 'Material Maker export failed' }
    $image = Get-Item (Join-Path $output 'wind_albedo.png')
    if ($image.LastWriteTimeUtc -lt $start -or $image.Length -lt 1024) { throw 'Missing or stale texture' }
    Copy-Item -LiteralPath $image.FullName -Destination (Join-Path $dest 'wind.png') -Force
} finally {
    if ($original -ne $guarded) { [IO.File]::WriteAllText($steam, $original) }
}
