# -*- coding: utf-8 -*-
"""生成随预构建包分发的中文说明与还原脚本（GBK + CRLF，供中文 Windows 直接打开）。

用法:  python tools/gen_stage_files.py <stage目录>
"""
import pathlib
import sys

STAGE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build/stage")

README = """\
雷电模拟器 9.2.00.0 (64 位) 精简深色版
================================================================

这个包已经替你做完了两件事，装完直接用，不用再跑任何脚本：

  1) 精简  —— 剔除渠道推广残留（ldplayerpartner.exe / ld2965.exe /
             partner\\ / partnername.data），装完不会冒出"雷电游戏中心"之类的东西。
  2) 深色  —— 界面换成深夜蓝黑 + 青色高亮。主程序 dnplayer 和"雷电多开器"
             两处的 dnresource.rcc 都已经换好。

----------------------------------------------------------------
安装
----------------------------------------------------------------
双击本 exe，选一个目录。建议纯英文短路径，例如  D:\\leidian
等待解压完成，它会自动：

  · 写入 HKCU\\SOFTWARE\\leidian\\ldplayer9 的 InstallDir / DataDir
  · 安装模拟器内核        dnrepairer.exe -RegServer
  · 桌面创建"雷电模拟器9"快捷方式

首次启动要初始化 Android 镜像，慢一点是正常的。

----------------------------------------------------------------
不想要深色皮肤？
----------------------------------------------------------------
先完全退出雷电（含多开器），然后双击 还原原版皮肤.bat。
它会用 _原版皮肤备份\\ 里的原版 rcc 覆盖回去，重启就是官方外观。

----------------------------------------------------------------
还能再砍，但本包没砍（按需自取）
----------------------------------------------------------------
  LDPlayer9\\log_zip             应用崩溃转储日志，跑久了会涨到几十 MB
  LDPlayer9\\crash_copyx86       模块崩溃日志
  LDPlayer9\\data\\welcome.mp4    首次启动的欢迎视频，约 3.7MB
  LDPlayer9\\ldplayerjccweb.exe   内嵌 web 组件，删了右键菜单少数项会没反应

这些文件是运行后才生成的，装完再删即可，删前先关雷电。

----------------------------------------------------------------
关于本包的来历
----------------------------------------------------------------
母本：雷电模拟器9(64)-9.2.00.0去广告-色版.exe（423Down 重打包）
处理：按 https://github.com/HMuSeaB/ldplayer9-slim 里的精简清单裁剪，
      再把该仓库的深色皮肤替换进去，用原 SFX 外壳重新封装。
      整个流程在 GitHub Actions 上跑，见 .github/workflows/build-premade.yml。

dnplayer.exe 保留官方签名（上海畅指网络）。
外层 SFX 壳本身无签名，这是所有改包的通例，哈希请以 Release 说明为准。
"""

RESTORE = """\
@echo off
chcp 936 >nul
setlocal
set "HERE=%~dp0"

if not exist "%HERE%LDPlayer9\\dnplayer.exe" goto nold
if not exist "%HERE%_原版皮肤备份\\dnresource.rcc" goto nobk

tasklist /fi "imagename eq dnplayer.exe" 2>nul | findstr /i "dnplayer.exe" >nul
if not errorlevel 1 goto busy
tasklist /fi "imagename eq dnmultiplayerex.exe" 2>nul | findstr /i "dnmultiplayerex.exe" >nul
if not errorlevel 1 goto busy
tasklist /fi "imagename eq dnmultiplayer.exe" 2>nul | findstr /i "dnmultiplayer.exe" >nul
if not errorlevel 1 goto busy

copy /y "%HERE%_原版皮肤备份\\dnresource.rcc" "%HERE%LDPlayer9\\dnresource.rcc" >nul
if errorlevel 1 goto fail
copy /y "%HERE%_原版皮肤备份\\dnresource.multiplayer.rcc" "%HERE%LDPlayer9\\ldmutiplayer\\dnresource.rcc" >nul
if errorlevel 1 goto fail

echo.
echo   已还原为官方皮肤，重启雷电即可生效。
echo.
pause
exit /b 0

:busy
echo.
echo   [x] 雷电正在运行，请先完全退出，包括多开器。
echo.
pause
exit /b 1

:nobk
echo.
echo   [x] 找不到 _原版皮肤备份\\dnresource.rcc
echo       这个包可能不完整。
echo.
pause
exit /b 1

:nold
echo.
echo   [x] 当前目录下没有 LDPlayer9\\dnplayer.exe
echo       请把本脚本放在雷电安装目录里再运行。
echo.
pause
exit /b 1

:fail
echo.
echo   [x] 覆盖失败，文件可能被占用。
echo       确认雷电已完全退出后重试。
echo.
pause
exit /b 1
"""

for name, text in (("说明.txt", README), ("还原原版皮肤.bat", RESTORE)):
    p = STAGE / name
    p.write_bytes(text.replace("\n", "\r\n").encode("gbk"))
    print("wrote", p, p.stat().st_size, "bytes")