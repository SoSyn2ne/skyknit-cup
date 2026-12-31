# Build the portable launcher ZIP from a tested Godot export. Never include local saves.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string] $Launcher,
    [Parameter(Mandatory)][string] $Engine,
    [Parameter(Mandatory)][string] $Pack,
    [Parameter(Mandatory)][string] $Tag,
    [Parameter(Mandatory)][string] $Output
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
if ($Tag -cnotmatch '\Awindows-[1-9][0-9]{0,15}-[0-9a-f]{7}\z') { throw "Invalid Windows tag: $Tag" }
$files = [ordered]@{
    'DragonRace.exe' = $Launcher
    'README-ko.md' = "$PSScriptRoot/README-ko.md"
    'game/DragonRace.exe' = $Engine
    'game/DragonRace.pck' = $Pack
    'game/README-ko.md' = "$PSScriptRoot/../../godot/README.md"
    'game/GODOT-LICENSE.txt' = "$PSScriptRoot/../tour_web/GODOT-LICENSE.txt"
    'game/GODOT-COPYRIGHT.txt' = "$PSScriptRoot/../tour_web/GODOT-COPYRIGHT.txt"
}
foreach ($file in $files.Values) {
    if (!(Get-Item -LiteralPath $file).Length) { throw "Empty package input: $file" }
}
foreach ($name in 'DragonRace.exe','game/DragonRace.exe','game/DragonRace.pck') {
    $expected = if ($name.EndsWith('.pck')) { 'GDPC' } else { 'MZ' }
    $source = [IO.File]::OpenRead((Resolve-Path -LiteralPath $files[$name]).Path)
    try {
        $header = [byte[]]::new($expected.Length)
        if ($source.Read($header, 0, $header.Length) -ne $header.Length -or
            [Text.Encoding]::ASCII.GetString($header) -cne $expected) { throw "Invalid package input: $name" }
    } finally { $source.Dispose() }
}

# ZipFile's Create mode fails if a package already exists. A retry needs a new destination.
$path = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
[IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path)) | Out-Null
$zip = [IO.Compression.ZipFile]::Open($path, [IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($name in $files.Keys) {
        $sourcePath = (Resolve-Path -LiteralPath $files[$name]).Path
        [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, $sourcePath, $name) | Out-Null
    }
    $bytes = [Text.Encoding]::ASCII.GetBytes($Tag)
    $version = $zip.CreateEntry('game/version.txt').Open()
    try { $version.Write($bytes, 0, $bytes.Length) } finally { $version.Dispose() }
} finally { $zip.Dispose() }

$zip = [IO.Compression.ZipFile]::OpenRead($path)
try {
    if ($zip.Entries.Count -ne ($files.Count + 1)) { throw 'Unexpected ZIP contents' }
    foreach ($name in $files.Keys) {
        $entry = $zip.GetEntry($name).Open()
        try { $actual = (Get-FileHash -InputStream $entry -Algorithm SHA256).Hash }
        finally { $entry.Dispose() }
        if ($actual -ne (Get-FileHash -LiteralPath $files[$name] -Algorithm SHA256).Hash) { throw "ZIP mismatch: $name" }
    }
    $reader = [IO.StreamReader]::new($zip.GetEntry('game/version.txt').Open())
    try { if ($reader.ReadToEnd() -cne $Tag) { throw 'ZIP version mismatch' } }
    finally { $reader.Dispose() }
} finally { $zip.Dispose() }
Write-Output "PASS verified $Tag ($path)"
