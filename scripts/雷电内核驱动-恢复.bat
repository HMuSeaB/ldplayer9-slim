@echo off
chcp 936 >nul
REM ============================================================
REM 还原雷电模拟器的内核驱动（撤销 1-禁用 脚本的改动）
REM 编码: GB18030 + CRLF
REM ============================================================
setlocal
net session >nul 2>&1
if not "%errorlevel%"=="0" (
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo [1/2] 重新绑定 Ld9BoxNetLwf 到网卡 ...
powershell -NoProfile -Command "$b=Get-NetAdapterBinding -ComponentID 'oracle_Ld9BoxNetLwf' -ErrorAction SilentlyContinue; if(-not $b){Write-Host '    没有找到该组件'; exit}; foreach($x in $b){ Enable-NetAdapterBinding -Name $x.Name -ComponentID $x.ComponentID -ErrorAction SilentlyContinue; Write-Host ('    ' + $x.Name + ' -> 已启用') }"

echo.
echo [2/2] 把 Ld9BoxSup 改回自动启动 ...
sc config Ld9BoxSup start= auto >nul 2>&1
if "%errorlevel%"=="0" (
    echo     已改回 auto
) else (
    echo     设置失败，请截图反馈
)

echo.
echo 完成。雷电模拟器可以正常启动了。
echo.
pause
exit /b
