# 深色皮肤实现

把雷电 9 的整套 DuiLib 界面换成深色。本文是实现细节，脚本本体在维护机上（`D:\leidian\theme\`），不随仓库发布。

## 原理

雷电 9 的界面不是 Qt，是 **DuiLib**：

- `xml_*.xml` 描述布局、颜色、字体
- `png` 提供九宫格贴图（`source` / `dest` / `corner` 三段切图）
- 全部打包进 `dnresource.rcc`

`dnresource.rcc` 是个**标准 7z 包**：LZMA2 压缩，签名 `37 7A BC AF 27 1C`，没有校验、没有加密。所以：

```
7za x  dnresource.rcc  →  改 xml/png  →  7za a -t7z -m0=lzma2  →  覆盖回去
```

雷电自己带的 `LDPlayer9\7za.exe` 就能干完整个流程，不需要额外工具。

两个包，各管一个程序：

| 路径 | 程序 |
|---|---|
| `LDPlayer9\dnresource.rcc` | `dnplayer.exe` |
| `LDPlayer9\ldmutiplayer\dnresource.rcc` | `dnmultiplayerex.exe` |

## 踩过的坑

### 1. 150% 缩放加载的是放大贴图

xml 里写的是 `file='common\btn_bg.png'`，但 DPI 150% 下程序实际读 `commonEnalarge\btn_bg.png`。只按 xml 引用去改图，按钮一个都不会变。同理还有 `mainbar5Enlarge\`、`enlarge200\`、`batchsetupEnlarge\` 等。**必须全量处理目录**。

### 2. `bkcolorIndex` 改不了

`bkcolorIndex="4"` 这类引用的是程序内代码里的调色板，不在 xml 里，只能改二进制。目前没动。

### 3. 窗口主体面板是整块浅灰图

`shadow_top.png` / `shadow_bottom-setup.png` 是窗口主体背景，不是外发光。按"浅色块→暗色渐变"处理会把标题带弄得脏，直接刷成纯面板色最干净。

### 4. 外发光阴影要跳过

`shadow_bottom.png` / `shadow_top.png` 里另有纯阴影层，本身是暗色 alpha 渐变，反相后会变成亮边。按文件名白名单跳过。

### 5. 多开器实际用哪个 xml

`xml_multis_player_rootwindow.xml`（736×556），不是 `xml_multi_player_rootwindow.xml`（696×556）。

## 配色

```python
P = {
    "PANEL":    "#14171D",   # 窗口 / 列表底
    "SURFACE":  "#1A1E26",   # 卡片、次级面板
    "SURFACE2": "#212632",   # 输入框、普通按钮
    "BORDER":   "#2B3140",   # 分隔线、描边
    "TEXT":     "#E6EAF2",   # 主文字
    "TEXT_DIM": "#9AA3B2",   # 次要 / 禁用文字
    "ACCENT":   "#38BDF8",   # 主按钮、链接、选中态
    "ACCENT_DK":"#0B4A66",   # 高亮按钮暗部
}
```

## 改色规则

xml 颜色按属性角色分三档处理：

| 角色 | 属性 | 处理 |
|---|---|---|
| 背景 | `bkcolor` `hotbkcolor` `pushbkcolor` `item*bkcolor` `selectedbkcolor` … | 按 HSV 明度分档压到 PANEL / SURFACE / SURFACE2 / BORDER；饱和度高的蓝紫（色相 180–340）→ ACCENT_DK |
| 文字 | `textcolor` `hottextcolor` `disabledtextcolor` `item*textcolor` … | 反相：暗字 → TEXT，中灰 → TEXT_DIM，白字保留，链接蓝 → ACCENT |
| 描边 | `bordercolor` `itemlinecolor` `thumbcolor` … | 统一压到 BORDER |

贴图按内容启发式：

| 条件 | 处理 |
|---|---|
| alpha 覆盖率 < 0.55 且平均亮度 < 0.45 且尺寸 ≤ 96px | 深色小图标 → 反成浅色（glyph 模式） |
| alpha 覆盖率 ≥ 0.45 且平均亮度 > 0.45 | 浅色整块 → 暗色渐变（surface 模式），蓝色部分转青 |
| 其它 | 跳过（照片、二维码、logo、外发光） |

## 验证状态

- 多开器：列表、按钮、复选框、下拉、搜索框、主按钮全部深色化 ✅
- 主程序启动页 + 标题栏 ✅
- 设置窗口那 170 多个对话框走同一套规则，**没逐个点开看过**。哪个窗口字看不见就单独调那个 xml

## 注意事项

- **带电替换主 `dnresource.rcc` 会让 `dnplayer.exe` 立刻退出**，游戏会话丢失。替换前必须确认进程全部退出
- 雷电在线更新会把这些文件整个替换，更新完要重跑一次（精简掉 `update\` 后正常不会自更新）
- 原始包要留备份，还原就是覆盖回去
