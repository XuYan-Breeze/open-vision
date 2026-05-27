#!/usr/bin/env python3
"""open-vision CLI —— 轻量入口，所有行为由 config 控制"""
import os
import sys
import json
import argparse
import re
from datetime import datetime

from .manager import VisionManager, load_config


# ── ANSI ───────────────────────────────────────────────────────────────────
RST = "\x1b[0m"
BLD = "\x1b[1m"

# 品牌色
C1 = "\x1b[38;2;0;180;220m"    # 蓝色（标题）
C2 = "\x1b[38;2;80;230;255m"   # 亮青（"See" 高亮）
C4 = "\x1b[38;2;130;150;210m"  # 浅紫蓝（边框、分隔线）

# 功能色
G = "\x1b[38;2;130;220;120m"   # 绿（flag、字符串）
R = "\x1b[38;2;255;90;90m"     # 红

# 灰度
G1 = "\x1b[38;2;160;160;160m"  # 浅灰
G2 = "\x1b[38;2;110;110;110m"  # 中灰
G3 = "\x1b[38;2;70;70;70m"     # 深灰
G4 = "\x1b[38;2;45;45;45m"     # 最深灰


# ── 工具函数 ───────────────────────────────────────────────────────────────

def _disp_w(s):
    """计算字符串在终端中的实际显示宽度（去掉 ANSI，中文字符算 2）"""
    plain = re.sub(r'\x1b\[[0-9;]*m', '', s)
    return sum(2 if ord(c) > 127 else 1 for c in plain)


def _box(lines, width=None):
    """生成带框的多行文本
    lines: [(prefix_color, text), ...] 或纯文本列表
    width: 固定框宽；None 时自动根据内容计算
    """
    # 统一格式
    formatted = []
    for item in lines:
        if isinstance(item, tuple):
            formatted.append(''.join(item))
        else:
            formatted.append(item)

    # 计算所需宽度（内容 + 左右各 2 空格）
    content_w = max(_disp_w(ln) for ln in formatted) if formatted else 0
    w = width if width is not None else content_w + 4

    out = []
    out.append(f"    {G4}╭{'─' * w}╮{RST}")
    for ln in formatted:
        pad = w - 4 - _disp_w(ln)
        out.append(f"    {G4}│{RST}  {ln}{' ' * max(pad, 0)}  {G4}│{RST}")
    out.append(f"    {G4}╰{'─' * w}╯{RST}")
    return '\n'.join(out)


# Block art 大字（figlet big 字体，56×8）
# 前两行左移29格，使 `(_)` 与下方 `I` 形字母 `| |` / `|_|` 对齐
_TITLE_BIG_RAW = [
    "                                     _     _             ",
    "                                    (_)   (_)            ",
    "   ___  _ __   ___ _ __ ________   ___ ___ _  ___  _ __  ",
    "  / _ \\| '_ \\ / _ \\ '_ \\______\\ \\ / / / __| |/ _ \\| '_ \\ ",
    " | (_) | |_) |  __/ | | |      \\ V /| \\__ \\ | (_) | | | |",
    "  \\___/| .__/ \\___|_| |_|       \\_/ |_|___/_|\\___/|_| |_|",
    "       |_|                                               ",
]


def _gradient_line(line, r1=0, g1=180, b1=220, r2=130, g2=220, b2=120):
    if not line.strip():
        return line
    chars = list(line)
    total = len(chars)
    out = []
    for i, ch in enumerate(chars):
        if ch == ' ':
            out.append(ch)
            continue
        t = i / max(total - 1, 1)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        out.append(f"\x1b[38;2;{r};{g};{b}m{ch}{RST}")
    return ''.join(out)


_TITLE_BIG = [_gradient_line(ln) for ln in _TITLE_BIG_RAW]


def _banner():
    if os.environ.get('OPEN_VISION_NO_LOGO'):
        return
    from . import __version__
    for line in _TITLE_BIG:
        print(f"  {line}")
    print(f"  {G1}config: ~/.open_vision/config.json                {C1}v{__version__}{RST}")
    print(f"  {C2}{'═' * 56}{RST}")
    print(f"  {G1}Give Text Models the Power to {C2}See{RST}{G1} the World{RST}")
    print(f"  {G4}{'─' * 70}{RST}")


def _ts():
    return f"{G2}{datetime.now():%H:%M}{RST}"


def _log(icon, color, msg):
    print(f"  {G2}{_ts()}{RST}  {color}{icon}{RST}  {msg}")


def _info(msg): _log("i", C1, msg)
def _ok(msg):   _log("✓", G, msg)
def _warn(msg): _log("!", C2, msg)


def _fail(msg):
    _log("✗", R, msg)
    sys.exit(1)


def _kv(key, val):
    print(f"         {G1}{key}{RST}  {val}")


def _divider():
    print(f"  {G4}{'─' * 70}{RST}")


def _panel(title, lines):
    try:
        term_w = os.get_terminal_size().columns
    except OSError:
        term_w = 80
    inner_w = term_w - 2
    top_pad = inner_w - _disp_w(f"── {title} ") - 1
    print(f"\n  {C4}── {BLD}{title}{RST}{C4} {'─' * max(top_pad, 0)}{RST}")
    for line in lines:
        print(f"    {line}")
    print(f"  {C4}{'─' * inner_w}{RST}\n")


def _help():
    from . import __version__
    # Block art 大字
    for line in _TITLE_BIG:
        print(f"  {line}")
    print(f"  {G1}config: ~/.open_vision/config.json                {C1}v{__version__}{RST}")
    print(f"  {C2}{'═' * 56}{RST}")
    print(f"  {G1}Give Text Models the Power to {C2}See{RST}{G1} the World{RST}")
    print(f"  {G4}{'─' * 70}{RST}")
    # USAGE
    print(f"  {C4}📋{RST}  {BLD}{C1}USAGE{RST}")
    print(_box([f"{C1}open-vision{RST} -i {G}<image>{RST} -p {G}<prompt>{RST}"]))
    print()
    # OPTIONS
    print(f"  {C4}⚙{RST}   {BLD}{C1}OPTIONS{RST}")
    print(_box([
        f"{G}-i{RST}{G1},{RST} {G}--image{RST}       {G1}图片/PDF 路径或 URL（可多次指定）{RST}",
        f"{G}-p{RST}{G1},{RST} {G}--prompt{RST}      {G1}提示词{RST}",
        f"{G}-v{RST}{G1},{RST} {G}--version{RST}     {G1}显示版本{RST}",
        f"{G}-h{RST}{G1},{RST} {G}--help{RST}        {G1}帮助信息{RST}",
    ]))
    print()
    # EXAMPLES
    print(f"  {C4}💻{RST}  {BLD}{C1}EXAMPLES{RST}")
    print(_box([
        f"{G2}$ open-vision{RST} -i photo.jpg -p {G}\"描述这张图\"{RST}",
        f"{G2}$ open-vision{RST} -i doc.pdf -p {G}\"总结文档\"{RST}",
        f"{G2}$ open-vision{RST} -i a.png -i b.png -p {G}\"对比差异\"{RST}",
    ]))


def _analyze(config, images, prompt):
    manager = VisionManager(config)
    provider = config.get('default_model', '未指定')

    _info(f"{C1}{provider}{RST} · {len(images)} file(s)")
    _divider()

    for img in images:
        _kv("input ", f"{G1}{img}{RST}")
    _kv("prompt", f"{prompt[:48]}{'…' if len(prompt) > 48 else ''}")
    _divider()

    result = manager.analyze(prompt=prompt, images=images)

    fmt = config.get('output_format', 'text')
    if fmt == 'json':
        text = json.dumps(result, ensure_ascii=False, indent=2)
    else:
        show_usage = config.get('show_usage', False)
        text = manager.format_result(result, show_usage=show_usage)

    _panel("result", text.split('\n'))
    _ok("完成")


def main():
    p = argparse.ArgumentParser(prog='open-vision', add_help=False)
    p.add_argument('-h', '--help',    action='store_true')
    p.add_argument('-v', '--version', action='store_true')
    p.add_argument('-i', '--image',   action='append')
    p.add_argument('-p', '--prompt')

    args = p.parse_args()

    if args.version:
        from . import __version__
        print(f"open-vision {__version__}")
        return

    if args.help or not args.image:
        _help()
        return

    if not args.prompt:
        _fail("请提供提示词 -p")

    try:
        config = load_config()
        _banner()
        _analyze(config, args.image, args.prompt)
    except FileNotFoundError as e:
        _fail(str(e))
    except ValueError as e:
        _fail(str(e))
    except ImportError as e:
        _fail(f"依赖缺失: {e}")
    except KeyboardInterrupt:
        _warn("已取消")
        sys.exit(130)
    except Exception as e:
        _fail(f"未知错误: {e}")


if __name__ == '__main__':
    main()
