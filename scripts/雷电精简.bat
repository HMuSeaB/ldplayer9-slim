@echo off
chcp 936 >nul
setlocal enabledelayedexpansion
REM ============================================================
REM  雷电模拟器9 绿色版 - 精简 / 还原（可复用到任意绿色版安装）
REM
REM  用法:
REM    雷电精简.bat            检测（只读，列出会被移走的文件，不动任何东西）
REM    雷电精简.bat apply      执行精简
REM    雷电精简.bat restore    还原（把精简时移走的文件全部移回）
REM
REM  安装目录默认从注册表 HKCU\SOFTWARE\leidian\ldplayer9 的 InstallDir 读
REM  也可以直接改下面的 LD 变量
REM
REM  注意: 清单用 CALL :item 逐条调用, 避免括号块里出现裸竖线
REM ============================================================

set "LD="
for /f "tokens=2,*" %%a in ('reg query "HKCU\SOFTWARE\leidian\ldplayer9" /v InstallDir 2^>nul ^| findstr /i "InstallDir"') do set "LD=%%b"
if not defined LD set "LD=D:\leidian"
if not exist "%LD%\LDPlayer9\dnplayer.exe" goto nold

set "BK=%LD%\_removed"
set "MODE=%~1"
if "%MODE%"=="" set "MODE=check"

REM ---------- 进程检查 ----------
set "RUNNING="
for %%p in (dnplayer.exe dnmultiplayerex.exe dnmultiplayer.exe ldplayerpartner.exe ld2965.exe ld6308.exe LDQQMiniGame.exe dnupdate.exe) do (
  tasklist /fi "imagename eq %%p" 2>nul | findstr /i "%%p" >nul
  if not errorlevel 1 set "RUNNING=!RUNNING! %%p"
)
if defined RUNNING (
  echo [x] 雷电相关进程还在运行:!RUNNING!
  echo     先把模拟器和多开器完全退出再跑本脚本。
  pause & exit /b 1
)

echo.
echo  安装目录: %LD%
echo.

REM ---------- 检测 ----------
set "HIT=0" & set "MISS=0"
call :each check
echo.
echo  待精简 !HIT! 项, 已处理 !MISS! 项

if /i "%MODE%"=="check" (
  echo.
  if !HIT! GTR 0 (
    echo  执行精简: 雷电精简.bat apply
  ) else (
    echo  已经是精简状态, 无需处理。
  )
  echo  还原:     雷电精简.bat restore
  echo.
  pause & exit /b 0
)

REM ---------- 执行精简 ----------
if /i "%MODE%"=="apply" (
  if not exist "%BK%" mkdir "%BK%"
  echo  移出到: %BK%
  echo.
  call :each apply
  echo.
  echo  完成。已移出的内容都在 %BK%
  echo  整体删除该目录 = 彻底清除; 雷电精简.bat restore = 还原。
  echo.
  pause & exit /b 0
)

REM ---------- 还原 ----------
if /i "%MODE%"=="restore" (
  if not exist "%BK%" (
    echo [x] 找不到备份目录 %BK%
    pause & exit /b 1
  )
  call :each restore
  echo.
  echo  完成。如果 %BK% 已经空了, 可以整个删掉。
  echo.
  pause & exit /b 0
)

echo [x] 未知参数: %MODE%  可用: apply / restore / 空
pause & exit /b 1


REM ============================================================
REM  清单: 相对安装根目录的路径  +  说明
REM ============================================================
:each
call :item %1 "LDPlayer9\ldinst_0900016000.exe" "官方完整安装器 564MB 绿色版用不到"
call :item %1 "LDPlayer9\update" "自动更新组件 dnupdate 570MB 删后断自更新"
call :item %1 "LDPlayer9\ldplayerpartner.exe" "广告弹窗模块本体"
call :item %1 "LDPlayer9\ld2965.exe" "广告弹窗模块副本 运行时改名1"
call :item %1 "LDPlayer9\ld6308.exe" "广告弹窗模块副本 运行时改名2"
call :item %1 "LDPlayer9\ldplayerpartner.7z" "广告弹窗模块压缩包 防重新解出"
call :item %1 "LDPlayer9\partner" "广告弹窗UI图片资源"
call :item %1 "LDPlayer9\partnername.data" "广告模块运行名标记 会被重新生成"
call :item %1 "LDPlayer9\LDQQMiniGame.exe" "QQ小游戏推广"
call :item %1 "ldmutiplayer\ldmnq32.exe" "多开器内置雷电4整包 371MB 未用"
REM 可选, 默认不动:
REM   LDPlayer9\ldplayerjccweb.exe   精彩中心web, 删后侧边栏精彩中心点了没反应
REM   LDPlayer9\log_zip              应用崩溃转储 60MB, 纯日志
REM   LDPlayer9\crash_copyx86        模拟器崩溃日志 7.6MB, 纯日志
REM   LDPlayer9\data\welcome.mp4     3.7MB 启动欢迎视频
exit /b


:item
if /i "%~1"=="check" goto item_check
if /i "%~1"=="apply" goto item_apply
if /i "%~1"=="restore" goto item_restore
exit /b

:item_check
if not exist "%LD%\%~2" (
  set /a MISS+=1
  exit /b
)
echo   [待精简] %~3
set /a HIT+=1
exit /b

:item_apply
if not exist "%LD%\%~2" (
  echo   [已处理] %~3
  exit /b
)
move /y "%LD%\%~2" "%BK%\" >nul 2>nul
if errorlevel 1 (
  echo   [失败-被占用] %~3
) else (
  echo   [已移出] %~3
)
exit /b

:item_restore
if not exist "%BK%\%~nx2" (
  echo   [不在备份里] %~3
  exit /b
)
move /y "%BK%\%~nx2" "%LD%\%~2" >nul 2>nul
if errorlevel 1 (
  echo   [还原失败] %~3
) else (
  echo   [已还原] %~3
)
exit /b


:nold
echo [x] 没找到 %LD%\LDPlayer9\dnplayer.exe
echo     改脚本顶部的 LD 变量, 或确认注册表 InstallDir 指向正确的绿色版目录。
pause & exit /b 1
