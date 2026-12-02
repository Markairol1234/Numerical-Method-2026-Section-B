$ErrorActionPreference = 'Stop'
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
$icon = Join-Path $PSScriptRoot 'assets\strux-icon.ico'
$source = Join-Path $PSScriptRoot 'packaging\STRUXLauncher.cs'
$stage = Join-Path $PSScriptRoot ('.test-tmp\strux-build-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage -Force | Out-Null
$exe = Join-Path $stage 'STRUX.exe'
& $compiler /nologo /target:winexe /optimize+ /reference:System.Windows.Forms.dll "/win32icon:$icon" "/out:$exe" $source
if ($LASTEXITCODE -ne 0) {
    throw "STRUX launcher build failed with exit code $LASTEXITCODE."
}
Move-Item -LiteralPath $exe -Destination (Join-Path $PSScriptRoot 'STRUX.exe') -Force
