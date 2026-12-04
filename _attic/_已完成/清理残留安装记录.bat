@echo off
chcp 936 >nul
REM ============================================================
REM 清理"雷电模拟器 9.1.98.0"这条假安装记录（残留卸载条目）
REM 来源: HKLM\SOFTWARE\WOW6432Node\...\Uninstall\leidian9
REM 该键下只剩卸载器指向，无有效信息，删除安全
REM 需管理员；本脚本只删这一个注册表键，不动文件
REM 编码: GB18030 + CRLF（勿存成 UTF-8）
REM ============================================================
setlocal
net session >nul 2>&1
if not "%errorlevel%"=="0" (
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

set "KEY=HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\leidian9"

reg query "%KEY%" >nul 2>&1
if not "%errorlevel%"=="0" (
    echo [跳过] 该记录已不存在
    goto :done
)

reg export "%KEY%" "%~dp0leidian9_regbackup.reg" /y >nul 2>&1
if not "%errorlevel%"=="0" (
    echo [中止] 备份失败，未做任何修改
    goto :done
)

reg delete "%KEY%" /f >nul 2>&1
if "%errorlevel%"=="0" (
    echo [完成] 已删除 雷电模拟器 9.1.98.0 残留记录
    echo        备份: %~dp0leidian9_regbackup.reg
) else (
    echo [失败] 删除未成功，请手动检查
)

:done
echo.
pause
exit /b
