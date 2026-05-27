#!/usr/bin/env python3
"""Skill 形态的 CLI 入口 —— 薄包装，调用 open_vision 核心包"""
import sys

# skill 安装时可能在独立目录，确保能 import 到核心包
try:
    from open_vision.cli import main
except ImportError:
    # 回退：skill 独立运行时直接用本地 manager
    import os
    import json
    import argparse
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'src'))
    from open_vision.cli import main

if __name__ == '__main__':
    main()
