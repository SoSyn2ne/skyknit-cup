# Serialize original art exports. The Blender UI, previews and speaker output stay off.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidatePattern('^[a-z]+_[a-z0-9_]+$')][string] $Model)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot ("blender\"+$Model+".py"))).Path
$out = Join-Path $repo "artifacts\grand-prix\world-tour"
$blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
$log = Join-Path $out ("qa\"+$Model+".log")
$tmp = Join-Path $out "tmp"
foreach ($dir in $tmp,(Split-Path $log -Parent)) {
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
}
$gate = Join-Path $tmp "blender-export.lock"
$until = [DateTime]::UtcNow.AddMinutes(9)
$lock = $null
while (!$lock -and [DateTime]::UtcNow -lt $until) {
    try {
        $lock = [IO.File]::Open($gate,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    } catch [IO.IOException] { Start-Sleep -Milliseconds 1500 }
}
if (!$lock) { throw "A preceding export did not complete" }
$saved = @{}
foreach ($name in "TEMP","TMP","OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","PYTHONDONTWRITEBYTECODE") {
    $saved[$name]=[Environment]::GetEnvironmentVariable($name)
}
try {
    $env:TEMP=$tmp
    $env:TMP=$tmp
    $env:OPENBLAS_NUM_THREADS='1'
    $env:OMP_NUM_THREADS='2'
    $env:PYTHONDONTWRITEBYTECODE='1'
    $python = Join-Path (Split-Path $blender -Parent) "4.5\python\bin\python.exe"
    & $python -B (Join-Path $PSScriptRoot "world_tour_blender.py") $Model
    $code = $LASTEXITCODE
    if (Test-Path -LiteralPath $log) { Get-Content -LiteralPath $log -Tail 7 -Encoding UTF8 }
    if ($code -ne 0) {
        if (Test-Path -LiteralPath ($log+'.err')) {
            Get-Content -LiteralPath ($log+'.err') -Tail 13 -Encoding UTF8
        }
        throw "Failed Blender export of $Model"
    }
} finally {
    foreach ($name in $saved.Keys) {
        [Environment]::SetEnvironmentVariable($name,$saved[$name])
    }
    $lock.Dispose()
}
