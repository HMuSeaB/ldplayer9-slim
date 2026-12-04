@echo off
chcp 936 >nul
REM ============================================================
REM 临时停用雷电模拟器的两个内核驱动（可一键还原）
REM   1) Ld9BoxNetLwf  NDIS6 桥接网络过滤驱动   -> 从所有网卡解绑
REM   2) Ld9BoxSup     VirtualBox 支持驱动      -> 改为按需启动
REM 目的: 观察蓝屏是否消失，用于判定蓝屏是否由雷电引起
REM 影响: 停用期间雷电模拟器无法启动（预期现象），日常上网不受影响
REM 编码: GB18030 + CRLF
REM ============================================================
setlocal
net session >nul 2>&1
if not "%errorlevel%"=="0" (
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo [1/2] 从网卡解绑 Ld9BoxNetLwf ...
powershell -NoProfile -Command "$b=Get-NetAdapterBinding -ComponentID 'oracle_Ld9BoxNetLwf' -ErrorAction SilentlyContinue; if(-not $b){Write-Host '    没有找到绑定'; exit}; foreach($x in $b){ Disable-NetAdapterBinding -Name $x.Name -ComponentID $x.ComponentID -ErrorAction SilentlyContinue; Write-Host ('    ' + $x.Name + ' -> 已解绑') }"

echo.
echo [2/2] 把 Ld9BoxSup 改成按需启动 ...
sc config Ld9BoxSup start= demand >nul 2>&1
if "%errorlevel%"=="0" (
    echo     已改为 demand（重启后才会真正不加载）
) else (
    echo     设置失败，可能服务名不对，请截图反馈
)

echo.
echo 完成。建议重启一次再观察。
echo 想恢复: 双击 2-恢复雷电内核驱动.bat
echo.
pause
exit /b
