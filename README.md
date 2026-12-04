# 雷电模拟器 9 绿色版 · 精简 + 深色皮肤

一套给雷电模拟器 9 绿色版做减法和换皮的脚本，全部可逆。

- **精简**：移走 1.5 GB 推广组件与冗余安装包，全程移动不删除，一条命令还原
- **皮肤**：把整套 DuiLib 界面换成深色（深夜蓝黑 + 青色高亮），同样可一键还原
- **驱动开关**：蓝屏排查用的成对开关（结论是雷电无责，留着备用）
- **预构建包**：不想跑脚本的，直接下 Release 里已经精简 + 换好肤的安装器

目标环境：雷电模拟器 **9.2.0.0** 绿色版（主程序为官方签名，外围推广组件由绿化包移除），Windows 10/11。

---

## 预构建包（不跑脚本，双击就完）

如果你只是想要一个装完就干净、就深色的雷电，不用碰下面任何命令：

| 文件 | 说明 |
|---|---|
| `9.64.-9.2.00.0.-.exe`（label 显示「去广告-色版 · 母本」） | **母本**。423Down 重打包的去广告绿化安装器，本仓库所有操作的对象 |
| `ldplayer9-9.2.00.0-slim-dark.exe`（label 显示「精简深色版」） | **预构建**。母本 + 精简清单 + 深色皮肤，用原 SFX 外壳重封装，解压即用 |

> GitHub 会清洗 Release 资产名：非 ASCII 一律剥掉、`( )` 换成 `.`，所以中文名落盘后是 `9.64.…` 这种残缺样子。中文名挂在 `label` 上，页面里能看到。**认文件按 SHA256，不按文件名。**

两个都在 Release 里。预构建包已经做完：

- 删掉 `ldplayerpartner.exe` / `ld2965.exe` / `partner\` / `partnername.data`（装完不会冒广告窗）
- 主程序和「雷电多开器」两处 `dnresource.rcc` 换成深色皮肤
- 附带 `说明.txt`，以及 `还原原版皮肤.bat` + `_原版皮肤备份\`，随时回官方外观

本机复现这一步：

```
scripts\制作预构建包.md      说明了完整流程
build\gen_stage_files.py     生成随包说明与还原脚本
```

重建要点：取母本前 106,956 字节做 SFX 壳（`Offset = 106956`），
改完 `stage\` 后用 `7za a -t7z -m0=lzma2:d=27 -mx=7 -mmt=2` 重新压，
再 `cat 壳 payload.7z > 成品.exe`。32 位 `7za.exe` 用 `-mmt=2`，线程多了会
`Can't allocate required memory!`（128 MB 字典 × 多线程超出 4 GB 地址空间）。

### 在云端跑

整条链已经做成了 GitHub Actions（[.github/workflows/build-premade.yml](.github/workflows/build-premade.yml)），
本机不参与压缩——1.6 GB 载荷的 LZMA2 `d=27` 很吃内存，跑在本机上会拖垮正在开的模拟器。

1. 仓库 **Actions → build-premade → Run workflow**
2. 它自己从 Release 取母本、`sha256sum -c` 验指纹、解包、精简、换肤、重封装
3. 产物 `雷电模拟器9(64)-9.2.00.0-精简深色版.exe` 直接以 `--clobber` 传回 Release

母本只需上传一次（506 MB）；之后换配色、调精简清单、改说明，都只改仓库里的小文件重跑即可。

---

## 精简

```
scripts\雷电精简.bat            检测，只列清单不动文件
scripts\雷电精简.bat apply      执行
scripts\雷电精简.bat restore    还原
```

安装目录自动从 `HKCU\SOFTWARE\leidian\ldplayer9\InstallDir` 读，读不到回落到 `D:\leidian`；换机器只改脚本顶部 `LD` 一行。**跑之前雷电必须完全退出**，脚本会检查进程。

移走的东西一律进 `<安装根>\_removed\`，不删除。移回原位即还原，整个删掉即彻底清除。

| 移出项 | 体积 | 理由 |
|---|---|---|
| `LDPlayer9\ldinst_0900016000.exe` | 564 MB | 官方完整安装器。绿色版注册内核走 `dnrepairer.exe -RegServer`，用不到 |
| `LDPlayer9\update\` | 570 MB | 自动更新器，内嵌整包。删掉同时断绝「官方安装器覆盖绿色版」的风险 |
| `ldmutiplayer\ldmnq32.exe` | 371 MB | 多开器内置的雷电4（32 位）整包，`pathconfig.ini` 指向的 `LDPlayer4` 目录通常根本不存在 |
| `ldplayerpartner.exe` / `ld2965.exe` / `ld6308.exe` | 3×1.2 MB | 同一文件的三份，右下角广告弹窗进程，运行时随机改名 |
| `ldplayerpartner.7z` + `partner\` | 1.6 MB | 弹窗 UI 和压缩包，留着会被运行时重新解出 |
| `partnername.data` | 20 B | 广告模块运行名标记，**移出后会被重新生成**，属正常现象 |
| `LDQQMiniGame.exe` | 167 KB | QQ 小游戏推广 |

合计 **1.5 GB**。

### 为什么光删文件就够

`dnplayer.exe` 里有 `LDPlayerPartnerCore::_threadDownload` 这类符号，说明主程序内置了广告下载线程。但广告模块本体、压缩包、UI 资源全移走后它无处可解，实测无弹窗。主程序本身**没有做任何字节修改**——保留官方签名比打补丁稳。

### 可选加固（默认不执行）

**屏蔽广告域名**（hosts，需管理员）：

```
127.0.0.1 middledata.ldmnq.com
127.0.0.1 activity-service.ldmnq.com
127.0.0.1 img.ldmnq.com
127.0.0.1 ldq-service.ldmnq.com
```

**别屏蔽** `res.ldmnq.com`（官方资源）和 `www.ldmnq.com`（官网）。

**清理模拟器内预装**（先启动模拟器，`adb` 就在 LDPlayer9 目录）：

```bat
cd /d <安装根>\LDPlayer9
adb connect 127.0.0.1:5555
adb shell pm uninstall --user 0 com.gh.gamecenter
adb shell pm uninstall --user 0 com.dragon.read
adb shell pm uninstall --user 0 com.xs.fm
adb shell pm uninstall --user 0 com.ss.android.article.video
```

`--user 0` 卸载可随系统重置恢复。**别动** `com.shenlan.m.reverse1999`（游戏本体）、`bin.mt.plus`（MT 管理器）、`com.android.flysilkworm`（系统核心）。

**停用后台服务**：

```bat
NET STOP LDPlayerSvr
SC CONFIG LDPlayerSvr start= disabled
```

### 还能再砍但没砍的

| 项目 | 体积 | 代价 |
|---|---|---|
| `LDPlayer9\log_zip\` | 61 MB | 应用崩溃转储（本项目实测样本是超星学习通 110 份），纯日志 |
| `LDPlayer9\crash_copyx86\` | 7.6 MB | 模拟器崩溃日志 |
| `LDPlayer9\ldplayerjccweb.exe` | 1.3 MB | 侧边栏「精彩中心」，删了点开没反应 |
| `LDPlayer9\data\welcome.mp4` | 3.7 MB | 启动欢迎视频 |
| `LDPlayer9\vms\` | 数十 GB | **虚拟机数据，装游戏的地方，绝对不要碰** |

---

## 深色皮肤

雷电 9 的界面是 **DuiLib**（`xml` 布局 + `png` 九宫格贴图），全部塞在 `dnresource.rcc` 里。而这个 `.rcc` 就是个普通 **7z 包**（LZMA2，签名 `37 7A BC AF 27 1C`），没有签名校验——所以改皮肤不需要碰二进制。

引擎在 `tools\duitheme.py`（numpy + Pillow），实现细节见 [docs/skin.md](docs/skin.md)。核心流程：

```
dnresource.rcc (7z) → 7za x 解包 → 改 xml 颜色 + 重绘 png → 7za a 重新打包 → 覆盖回去
```

两个包都要换：

| 包 | 谁在用 |
|---|---|
| `<安装根>\LDPlayer9\dnresource.rcc` | `dnplayer.exe` 主程序 |
| `<安装根>\LDPlayer9\ldmutiplayer\dnresource.rcc` | `dnmultiplayerex.exe` 多开器 |

---

## 内核驱动开关（排查工具，平时别碰）

| 文件 | 作用 |
|---|---|
| `scripts\雷电内核驱动-禁用.bat` | 解绑所有网卡上的 NDIS 轻量筛选器 `oracle_Ld9BoxNetLwf`，`Ld9BoxSup` 服务从 `auto` 改 `demand` |
| `scripts\雷电内核驱动-恢复.bat` | 反向操作 |

2026-11 蓝屏排查时做的成对对照实验脚本。**结论是没跑过、也不用跑**：符号级分析确认崩溃点在 `nt!ExpGetPoolTagInfoTarget`，崩在 CPU 空闲 DPC 路径上，崩溃瞬间雷电驱动和 ACE 模块都不在场，雷电不是元凶。留着只是为了以后排查别的嫌疑时有现成开关。

---

## 换机器怎么用

1. 装雷电 9 绿色版（或官方 9.2.0.0，但官方版没有绿化处理，`dnrepairer -RegServer` 那步要自己跑）
2. 双击 `scripts\雷电精简.bat` 看清单，确认无误后 `apply`
3. 需要深色界面按 [docs/skin.md](docs/skin.md) 操作
4. 脚本只依赖系统自带命令 + `LDPlayer9\7za.exe`

## 目录

```
scripts\   精简 / 还原 / 内核驱动开关
assets\    安装母本（506MB，被 .gitignore 排除，本地留存）
docs\      皮肤实现细节（skin.md）+ 版本与安卓内核（版本与安卓内核.md）
tools\     duitheme.py 改色引擎 / gen_stage_files.py 随包文件生成
build\     预构建工作区，本地重建时才有（全部 .gitignore；走 CI 则不需要）
_attic\    已被取代的旧脚本与调研记录，只作存档
```

## 已知副作用

- 移走 `update\` 后不再自动更新；以后升级 = 手动下新绿色版
- 移走 `ldplayerjccweb.exe`（可选）后侧边栏「精彩中心」点了没反应，其余功能无关
- 移走 `ldmnq32.exe` 后多开器「添加雷电4/旧版模拟器」不可用；只用雷电 9 可放心
- 带电替换 `dnresource.rcc` 会让 `dnplayer.exe` 直接退出，游戏会话丢失——所有替换脚本都应先查进程
