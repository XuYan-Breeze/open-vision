#!/usr/bin/env python3
"""open-vision CLI —— 轻量入口，所有行为由 config 控制"""
import os
import sys
import json
import argparse

from .manager import VisionManager, load_config


LOGO = """\n\
\x1b[36m  ┌─────────────────────────────────┐\x1b[0m
\x1b[36m  │  \x1b[96m┌──────────┐\x1b[36m                    │\x1b[0m
\x1b[36m  │  \x1b[96m│ \x1b[97m╭──────╮\x1b[96m │\x1b[36m    Open Vision     │\x1b[0m
\x1b[36m  │  \x1b[96m│ \x1b[97m│  \x1b[96m◉\x1b[97m   │\x1b[96m │\x1b[36m                    │\x1b[0m
\x1b[36m  │  \x1b[96m│ \x1b[97m│  \x1b[96m‿\x1b[97m   │\x1b[96m │\x1b[36m    \x1b[90mUnified Vision  │\x1b[0m
\x1b[36m  │  \x1b[96m│ \x1b[97m╰──────╯\x1b[96m │\x1b[36m    \x1b[90mModel Gateway   │\x1b[0m
\x1b[36m  │  \x1b[96m└──────────┘\x1b[36m                    │\x1b[0m
\x1b[36m  └─────────────────────────────────┘\x1b[0m
"""


def _print_logo():
    if not os.environ.get('OPEN_VISION_NO_LOGO'):
        print(LOGO, end="")


def main():
    parser = argparse.ArgumentParser(
        prog='open-vision',
        description='统一 OpenAI 兼容协议的视觉模型调用工具',
        add_help=False,
    )
    parser.add_argument('-h', '--help', action='store_true', help='显示帮助信息')
    subparsers = parser.add_subparsers(dest='command', help='命令')

    analyze_parser = subparsers.add_parser('analyze', help='分析图片')
    analyze_parser.add_argument('--image', action='append', help='图片/PDF 路径或 URL（可多次指定）')
    analyze_parser.add_argument('--prompt', required=True, help='提示词')
    analyze_parser.add_argument('--config', help='配置文件路径')

    args = parser.parse_args()

    if not args.command or args.help:
        _print_logo()
        parser.print_help()
        return

    try:
        config = load_config(args.config)
        manager = VisionManager(config)

        if args.command == 'analyze':
            if not args.image:
                print("错误：请至少提供一张图片或 PDF (--image)")
                sys.exit(1)

            _print_logo()

            result = manager.analyze(
                prompt=args.prompt,
                images=args.image,
            )

            output_format = config.get('output_format', 'text')
            if output_format == 'json':
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                show_usage = config.get('show_usage', False)
                print(manager.format_result(result, show_usage=show_usage))

    except FileNotFoundError as e:
        print(f"错误：{e}")
        sys.exit(1)
    except ValueError as e:
        print(f"错误：{e}")
        sys.exit(1)
    except ImportError as e:
        print(f"依赖缺失：{e}")
        sys.exit(1)
    except Exception as e:
        print(f"发生错误：{e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
