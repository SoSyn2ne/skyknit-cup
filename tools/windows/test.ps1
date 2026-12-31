$ErrorActionPreference = 'Stop'
$out = Join-Path (Resolve-Path "$PSScriptRoot/../..") ('artifacts/windows-tests/' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $out -Force | Out-Null
$exe = Join-Path $out 'tests.exe'
& "$PSScriptRoot/build.ps1" -Output $exe -Tests
& $exe
if ($LASTEXITCODE -ne 0) { throw 'Windows update checks failed' }
