' AlecaFrame-ZH 静默启动包装
' wscript 运行 .ps1 不创建控制台窗口，彻底消除 conhost 一闪
' 错误信息照常写入 %LOCALAPPDATA%\AlecaFrame-ZH-Patch\launcher.log
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
ps1 = scriptDir & "\Start-AlecaFrame-ZH.ps1"
shell.Run "powershell.exe -NoProfile -ExecutionPolicy Bypass -File """ & ps1 & """", 0, False
