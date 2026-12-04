@ECHO OFF&(PUSHD "%~DP0")
REM ============================================================
REM 雷电模拟器9 绿色版 精简脚本 v2 (GBK编码, 可回滚)
REM 方式: 把推广/冗余组件移动到 D:\leidian\_removed\, 不直接删除
REM 还原: 把 _removed 下对应文件或文件夹移回原路径即可
REM ============================================================

set "SRC=D:\leidian"
set "BK=%SRC%\_removed"

ECHO.
ECHO  即将把推广与冗余组件移动到: %BK%
ECHO  全程不删除, 可随时移回还原。
ECHO.
PAUSE

taskkill /f /im ld2965.exe >NUL 2>NUL
taskkill /f /im ld6308.exe >NUL 2>NUL
taskkill /f /im ldplayerpartner.exe >NUL 2>NUL
taskkill /f /im LDQQMiniGame.exe >NUL 2>NUL
taskkill /f /im dnupdate.exe >NUL 2>NUL

IF NOT EXIST "%BK%" MKDIR "%BK%"

ECHO.
CALL :mv "%SRC%\LDPlayer9\ldinst_0900016000.exe" "官方完整安装器564MB 绿色版用不到"
CALL :mv "%SRC%\LDPlayer9\update" "自动更新组件dnupdate 570MB 删后断自更新"
CALL :mv "%SRC%\ldmutiplayer\ldmnq32.exe" "多开器内置雷电4整包371MB 未用"
CALL :mv "%SRC%\LDPlayer9\ldplayerpartner.exe" "广告弹窗模块本体"
CALL :mv "%SRC%\LDPlayer9\ld2965.exe" "广告弹窗模块副本-运行时改名1"
CALL :mv "%SRC%\LDPlayer9\ld6308.exe" "广告弹窗模块副本-运行时改名2"
CALL :mv "%SRC%\LDPlayer9\ldplayerpartner.7z" "广告弹窗模块压缩包-防重新解出"
CALL :mv "%SRC%\LDPlayer9\partner" "广告弹窗UI图片资源"
CALL :mv "%SRC%\LDPlayer9\partnername.data" "广告模块运行名标记"
CALL :mv "%SRC%\LDPlayer9\LDQQMiniGame.exe" "QQ小游戏推广"
REM 可选: ldplayerjccweb.exe 精彩中心web, 删后侧边栏精彩中心无反应
REM CALL :mv "%SRC%\LDPlayer9\ldplayerjccweb.exe" "精彩中心web-可选"
REM 可选: 停用后台服务LDPlayerSvr(后台下载/推广同步, 核心功能不依赖)
REM NET STOP LDPlayerSvr
REM SC CONFIG LDPlayerSvr start= disabled

ECHO.
ECHO  完成。已移出的内容都在 %BK%
ECHO  整体删除该目录=彻底清除; 移回原位=还原。
ECHO.
PAUSE
EXIT /B

:mv
IF EXIST "%~1" (
    MOVE /Y "%~1" "%BK%" >NUL 2>NUL
    IF NOT ERRORLEVEL 1 (
        ECHO  [已移出] %~2
    ) ELSE (
        ECHO  [移出失败, 可能被占用] %~2
    )
) ELSE (
    ECHO  [不存在, 跳过] %~2
)
EXIT /B
