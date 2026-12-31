param(
    [Parameter(Mandatory=$true)][string]$Output,
    [switch]$Tests
)
$ErrorActionPreference = 'Stop'
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$Output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
$files = @("$PSScriptRoot\Update.cs", "$PSScriptRoot\Launcher.cs")
$options = @('/nologo', '/optimize+', '/warnaserror+', '/codepage:65001', '/platform:x64',
    '/r:System.IO.Compression.dll', '/r:System.Net.Http.dll', '/r:System.Web.Extensions.dll',
    '/r:System.Windows.Forms.dll', '/r:System.Drawing.dll', "/out:$Output")
if ($Tests) {
    $files += "$PSScriptRoot\UpdateTests.cs"
    $options += '/main:UpdateTests', '/target:exe'
} else {
    # A Windows icon can carry a PNG verbatim. Reuse the app's existing crest.
    $png = [IO.File]::ReadAllBytes((Resolve-Path "$PSScriptRoot/../tour_web/icon-192.png"))
    $icon = $Output + '.ico'
    $header = [byte[]](0,0,1,0,1,0,192,192,0,0,1,0,32,0)
    [IO.File]::WriteAllBytes($icon, $header + [BitConverter]::GetBytes([int]$png.Length) + [BitConverter]::GetBytes(22) + $png)
    $options += '/target:winexe', "/win32icon:$icon"
}
& $csc @options @files
if ($LASTEXITCODE -ne 0) { throw 'Launcher compilation failed' }
