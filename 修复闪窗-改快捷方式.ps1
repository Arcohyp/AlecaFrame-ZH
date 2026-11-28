# 一次性小工具：把桌面 AlecaFrame-ZH 快捷方式改为零闪窗启动
# 原理：快捷方式 Target 改为 wscript.exe + Start-AlecaFrame-ZH-Silent.vbs
#       wscript 启动 .ps1 全程无控制台窗口，彻底消除终端一闪
# 用法：双击本文件（或右键"使用 PowerShell 运行"）
$ErrorActionPreference = "Stop"

$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "AlecaFrame-ZH.lnk"
if (-not (Test-Path -LiteralPath $shortcutPath)) {
    Write-Host "未找到桌面快捷方式：$shortcutPath（请先运行 Install.cmd）" -ForegroundColor Yellow
    pause
    exit 1
}

$silentLauncher = Join-Path $PSScriptRoot "Start-AlecaFrame-ZH-Silent.vbs"
if (-not (Test-Path -LiteralPath $silentLauncher)) {
    Write-Host "缺少静默包装文件：$silentLauncher" -ForegroundColor Red
    pause
    exit 1
}

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$oldTarget = $shortcut.TargetPath

$shortcut.TargetPath = "$env:SystemRoot\System32\wscript.exe"
$shortcut.Arguments = "//nologo `"$silentLauncher`""
$shortcut.WorkingDirectory = $PSScriptRoot
$shortcut.Save()

Write-Host ""
Write-Host "已完成：快捷方式改为零闪窗启动" -ForegroundColor Green
Write-Host "  旧方式：$oldTarget"
Write-Host "  新方式：wscript.exe -> Start-AlecaFrame-ZH-Silent.vbs"
Write-Host ""
Write-Host "现在双击桌面 AlecaFrame-ZH 应该完全无终端弹窗。"
pause
