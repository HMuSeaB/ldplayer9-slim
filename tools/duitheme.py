# -*- coding: utf-8 -*-
"""
DuiLib 皮肤深色化引擎（雷电模拟器 dnresource.rcc）
XML: 按属性角色重映射颜色   PNG: 内容启发式暗色化/图标反色
"""
import argparse, colorsys, os, re, sys

P = {
    "PANEL":    "#14171D",
    "SURFACE":  "#1A1E26",
    "SURFACE2": "#212632",
    "BORDER":   "#2B3140",
    "TEXT":     "#E6EAF2",
    "TEXT_DIM": "#9AA3B2",
    "ACCENT":   "#38BDF8",
    "ACCENT_DK":"#0B4A66",
}

def hx(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))

BG_ROLE = {'bkcolor', 'hotbkcolor', 'pushbkcolor', 'nativebkcolor', 'itembkcolor',
           'itemselectedbkcolor', 'itemhotbkcolor', 'itemdisabledbkcolor',
           'itemaltbkcolor', 'selectedbkcolor', 'disabledbkcolor', 'focusbkcolor'}
TXT_ROLE = {'textcolor', 'hottextcolor', 'pushedtextcolor', 'selectedtextcolor',
            'focusedtextcolor', 'disabledtextcolor', 'itemtextcolor', 'itemselectedtextcolor',
            'itemhottextcolor', 'itemdisabledtextcolor', 'linkfontcolor', 'showtextcolor',
            'forecolor', 'textselectedcolor'}
BORDER_ROLE = {'bordercolor', 'focusbordercolor', 'hotbordercolor', 'itemlinecolor', 'thumbcolor'}


def parse_color(s):
    h = s.strip().lstrip('#')
    if len(h) == 8:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)
    if len(h) == 6:
        return 255, int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return None


def fmt(a, r, g, b):
    cl = lambda x: max(0, min(255, int(x)))
    return '#%02X%02X%02X%02X' % (a, cl(r), cl(g), cl(b))


def map_bg(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s > 0.30:
        hue = h * 360
        if (180 <= hue <= 340) and v > 0.55:
            return hx(P["ACCENT_DK"])
        return (r, g, b)
    if v >= 0.88: return hx(P["PANEL"])
    if v >= 0.72: return hx(P["SURFACE"])
    if v >= 0.50: return hx(P["SURFACE2"])
    if v >= 0.28: return hx(P["BORDER"])
    return (r, g, b)


def map_text(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s > 0.30:
        hue = h * 360
        if 180 <= hue <= 280: return hx(P["ACCENT"])
        return (r, g, b)
    if v <= 0.32: return hx(P["TEXT"])
    if v <= 0.82: return hx(P["TEXT_DIM"])
    return (r, g, b)


def map_border(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s > 0.35: return (r, g, b)
    if v >= 0.30: return hx(P["BORDER"])
    return (r, g, b)


COLOR_ATTR_RE = re.compile(r'(\b[A-Za-z_]\w*)\s*=\s*"(#[0-9A-Fa-f]{6,8})"')


def transform_xml(text):
    n = [0]

    def repl(m):
        attr, val = m.group(1), m.group(2)
        low = attr.lower()
        if low not in BG_ROLE and low not in TXT_ROLE and low not in BORDER_ROLE:
            return m.group(0)
        pc = parse_color(val)
        if not pc:
            return m.group(0)
        a, r, g, b = pc
        if a == 0:
            return m.group(0)
        if low in BG_ROLE:
            nr, ng, nb = map_bg(r, g, b)
        elif low in TXT_ROLE:
            nr, ng, nb = map_text(r, g, b)
        else:
            nr, ng, nb = map_border(r, g, b)
        new = fmt(a, nr, ng, nb)
        if new.upper() != val.upper():
            n[0] += 1
        return '%s="%s"' % (attr, new)

    out = COLOR_ATTR_RE.sub(repl, text)
    return out, n[0]


SKIP_NAME = re.compile(r'(user_head|portrait|avatar|banner|screenshot|ad_|loadingbk|news|gameicon|_round_|qr|logo)', re.I)
# 窗口外发光阴影：本身是暗色 alpha 渐变，改了反而出现亮边
KEEP_OUTER_SHADOW = re.compile(r'^shadow_(bottom|top)\.png$', re.I)
# 这些是"窗口主体面板"贴图（浅灰整块），直接刷成面板色最干净
PANEL_FILL = re.compile(r'^shadow_(top|bottom-setup)\.png$', re.I)


def panel_fill(path):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert('RGBA')
    arr = np.asarray(im).copy()
    arr[..., 0], arr[..., 1], arr[..., 2] = hx(P["PANEL"])
    Image.fromarray(arr, 'RGBA').save(path)
    return ('panel',)


def img_transform(path):
    import numpy as np
    from PIL import Image
    im = Image.open(path)
    if im.mode not in ('RGBA', 'RGB'):
        return None
    im = im.convert('RGBA')
    arr = np.asarray(im).astype(np.float32) / 255.0
    rgb = arr[..., :3]; alpha = arr[..., 3]
    mx = rgb.max(axis=2); mn = rgb.min(axis=2)
    v = mx
    s = np.where(mx > 1e-5, (mx - mn) / np.maximum(mx, 1e-5), 0.0)
    mask = alpha > 0.03
    vis = int(mask.sum())
    if vis == 0:
        return None
    cov = vis / (im.size[0] * im.size[1])
    mv = float(v[mask].mean()); ms = float(s[mask].mean())

    panel = np.array(hx(P["PANEL"]), np.float32) / 255.0
    light = np.array(hx(P["TEXT"]), np.float32) / 255.0
    acc = np.array(hx(P["ACCENT"]), np.float32) / 255.0
    accd = np.array(hx(P["ACCENT_DK"]), np.float32) / 255.0

    if cov < 0.55 and mv < 0.45 and max(im.size) <= 96:
        mode = 'glyph'
    elif cov >= 0.45 and mv > 0.45:
        mode = 'surface'
    else:
        return None

    teal = (rgb[..., 2] >= rgb[..., 0]) & (s > 0.25)   # 偏蓝/青
    L = 1.0 - v
    neutral_out = panel[None, None, :] + (light - panel)[None, None, :] * np.power(L, 0.9)[..., None]
    accent_out = accd[None, None, :] + (acc - accd)[None, None, :] * np.clip(0.34 + L * 0.66, 0, 1)[..., None]
    out = np.where((teal & (mode == 'surface'))[..., None], accent_out, neutral_out)
    res = np.concatenate([np.clip(out, 0, 1) * 255.0, alpha[..., None] * 255.0], axis=2)
    Image.fromarray(res.astype(np.uint8), 'RGBA').save(path, optimize=False)
    return mode, round(cov, 2), round(mv, 2), round(ms, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--no-images', action='store_true')
    ap.add_argument('--refs-only', action='store_true', help='只处理 xml 里引用到的图片')
    a = ap.parse_args()
    root = a.dir
    xmls, imgs = [], []
    for dp, dn, fn in os.walk(root):
        for f in fn:
            p = os.path.join(dp, f)
            if f.lower().endswith('.xml'): xmls.append(p)
            elif f.lower().endswith('.png'): imgs.append(p)

    refs = set()
    if a.refs_only:
        for p in xmls:
            t = open(p, 'rb').read().decode('utf-8', 'surrogateescape')
            for m in re.finditer(r"file\s*=\s*(?:&apos;|&#39;|')([^'&]+?)(?:&apos;|&#39;|')", t):
                refs.add(os.path.normcase(os.path.join(root, m.group(1).replace('\\', '/'))))

    total = 0
    for p in xmls:
        raw = open(p, 'rb').read()
        txt = raw.decode('utf-8', 'surrogateescape')
        new, n = transform_xml(txt)
        total += n
        if a.apply and new != txt:
            open(p, 'wb').write(new.encode('utf-8', 'surrogateescape'))
        elif a.report and n:
            print('  %-45s %3d' % (os.path.relpath(p, root), n))
    print('XML: %d files, %d color attrs changed' % (len(xmls), total))
    if a.no_images:
        return
    cnt = {}
    for p in imgs:
        rel = os.path.relpath(p, root)
        base = os.path.basename(rel)
        if SKIP_NAME.search(rel) or KEEP_OUTER_SHADOW.match(base):
            continue
        if a.refs_only and os.path.normcase(p) not in refs:
            continue
        try:
            if a.apply and PANEL_FILL.match(base):
                r = panel_fill(p)
            else:
                r = img_transform(p) if a.apply else None
        except Exception as e:
            print('  IMG ERR', rel, e); continue
        if a.apply and r:
            cnt[r[0]] = cnt.get(r[0], 0) + 1
            if a.report:
                print('  IMG %-46s %-7s cov=%s v=%s s=%s' % (rel, r[0], r[1], r[2], r[3]))
    if a.apply:
        print('IMG transformed:', cnt)


if __name__ == '__main__':
    main()
