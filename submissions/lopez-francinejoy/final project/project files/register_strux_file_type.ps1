param([string]$Pythonw, [switch]$DesktopShortcut)

$ErrorActionPreference = 'Stop'
$launcher = Join-Path $PSScriptRoot 'STRUX.exe'
if (-not $Pythonw -and -not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
    $runtimes = @(
        (Join-Path $PSScriptRoot '.venv\Scripts\pythonw.exe')
        (Join-Path $env:LOCALAPPDATA 'Forth_Bridge_Project\.venv\Scripts\pythonw.exe')
    )
    $Pythonw = $runtimes | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
}
if ($Pythonw) {
    $Pythonw = (Resolve-Path -LiteralPath $Pythonw).Path
    $application = Join-Path $PSScriptRoot 'bridge_app.py'
    $openCommand = '"{0}" "{1}" "%1"' -f $Pythonw, $application
} elseif (Test-Path -LiteralPath $launcher -PathType Leaf) {
    $openCommand = '"{0}" "%1"' -f $launcher
} else {
    throw 'Build STRUX.exe first or pass the Pythonw path from the working project environment.'
}
$icon = Join-Path $PSScriptRoot 'assets\strux-icon.ico'
Add-Type -Path (Join-Path $PSScriptRoot 'packaging\STRUXShell.cs')
if ($DesktopShortcut) {
    if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
        throw 'Build STRUX.exe before creating its shortcut.'
    }
    $ShortcutDirectory = [Environment]::GetFolderPath('DesktopDirectory')
    if (-not $ShortcutDirectory -or -not (Test-Path -LiteralPath $ShortcutDirectory -PathType Container)) {
        throw 'The Windows desktop shortcut directory is unavailable.'
    }
    $shortcutPath = Join-Path $ShortcutDirectory 'STRUX.lnk'
    $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $launcher
    $shortcut.WorkingDirectory = $PSScriptRoot
    $shortcut.IconLocation = "$launcher,0"
    $shortcut.Description = 'STRUX - 3D Structural Analysis'
    $shortcut.Save()
    [STRUXShell]::SetShortcutIdentity($shortcutPath, 'STRUX.Academic.ForthBridge')
}
$classes = 'HKCU:\Software\Classes'
$type = Join-Path $classes 'STRUX.Project'
$extension = Join-Path $classes '.strx'
$openWith = Join-Path $extension 'OpenWithProgids'
$defaultIcon = Join-Path $type 'DefaultIcon'
$shell = Join-Path $type 'shell'
$open = Join-Path $shell 'open'
$command = Join-Path $open 'command'
foreach ($key in @($type, $extension, $openWith, $defaultIcon, $shell, $open, $command)) {
    if (-not (Test-Path -LiteralPath $key)) {
        New-Item -Path $key | Out-Null
    }
}
Set-Item -LiteralPath $type -Value 'STRUX Project'
Set-Item -LiteralPath $defaultIcon -Value ('"{0}",0' -f $icon)
Set-Item -LiteralPath $command -Value $openCommand
New-ItemProperty -LiteralPath $openWith -Name 'STRUX.Project' -PropertyType String -Value '' -Force | Out-Null
if (-not (Get-Item -LiteralPath $extension).GetValue('')) {
    Set-Item -LiteralPath $extension -Value 'STRUX.Project'
}
[STRUXShell]::RefreshAssociations()
