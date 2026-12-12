@echo off
setlocal
set "ASTER_PORT="
for /f "delims=" %%P in ('powershell.exe -NoProfile -Command "$v=Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings'; if($v.ProxyEnable -eq 1 -and $v.ProxyServer -match '^127\.0\.0\.1:(\d{1,5})$'){ $p=[int]$Matches[1]; $c=New-Object Net.Sockets.TcpClient; try{$c.Connect('127.0.0.1',$p); $p}finally{$c.Dispose()} }"') do set "ASTER_PORT=%%P"
if not defined ASTER_PORT (
 echo No active loopback system proxy. Claude Code was not started.
 exit /b 1
)
set "HTTPS_PROXY=http://127.0.0.1:%ASTER_PORT%"
set "HTTP_PROXY=%HTTPS_PROXY%"
set "NO_PROXY=localhost,127.0.0.1,::1"
claude.cmd %*
