# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
将 FastAPI 后端打包为 Windows 独立可执行文件 (exe)

依赖说明：
  - PyInstaller (GPL License) - 用于打包 Python 应用为独立可执行文件
  - OpenCV / opencv-python (Apache 2.0 License) - 计算机视觉库，用于摄像头采集
  - LangGraph / LangChain (MIT License) - AI 工作流状态机编排
  - numpy (BSD License) - 科学计算库
"""
import sys
import glob as _glob
from pathlib import Path
from PyInstaller.utils.hooks import collect_dynamic_libs, collect_submodules

block_cipher = None

# -- Prompt 模板文件收集 --
# 将 src/prompts/ 下所有 .md 提示词模板文件打包进可执行文件
prompts_dir = Path('src/prompts')
prompts_datas = [(str(p), str(p.parent)) for p in prompts_dir.glob('*.md')]

# -- OpenCV 二进制库收集（摄像头依赖） --
# 收集 OpenCV 动态链接库和子模块，确保 cv2.VideoCapture 在打包后正常工作
_cv2_binaries = collect_dynamic_libs('cv2')
_cv2_hidden = collect_submodules('cv2')

a = Analysis(
    ['main.py'],  # 入口脚本
    pathex=[],
    binaries=[*_cv2_binaries],  # OpenCV 动态库
    datas=[
        ('config.yaml', '.'),  # 配置文件放在可执行文件同级目录
        *prompts_datas,  # 提示词模板文件
    ],
    hiddenimports=[
        *_cv2_hidden,  # OpenCV 子模块

        # -- 动态导入的格式模块（通过 importlib.import_module 加载） --
        'src.formats',
        'src.formats.resume_parse_format',
        'src.formats.question_generate_format',
        'src.formats.score_analyze_format',
        'src.formats.follow_up_format',
        'src.formats.emotion_analyze_format',
        'src.formats.resume_optimize_format',
        'src.formats.job_search_format',
        'src.formats.final_report_format',

        # -- 包初始化模块 --
        'src',
        'src.agents',
        'src.services',
        'src.graph',
        'src.utils',
        'src.prompts',

        # -- Agent 类（显式声明确保被打包） --
        'src.agents.agent',
        'src.agents.resume_parse_agent',
        'src.agents.question_generate_agent',
        'src.agents.score_analyze_agent',
        'src.agents.follow_up_agent',
        'src.agents.emotion_analyze_agent',
        'src.agents.final_report_agent',
        'src.agents.resume_optimize_agent',
        'src.agents.job_search_agent',

        # -- 第三方库子模块（非标准导入路径） --
        'langgraph.checkpoint.memory',  # LangGraph 状态持久化 (MIT License)
        'langchain_community.chat_models.tongyi',  # 通义千问 Chat 模型集成 (MIT License)
        'numpy',       # 数值计算 (BSD License)
        'numpy._core',
        'numpy._core.multiarray',
        'websocket',   # WebSocket 客户端（用于 DashScope ASR 实时流）
        'websocket._core',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',     # GUI 库，服务端不需要
        'unittest',    # 测试框架
        'test',        # 测试模块
        'pytest',      # 测试框架
        'setuptools',  # 包管理工具
        'pip',         # 包管理工具
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='fastapi-backend',  # 生成的可执行文件名
    debug=False,             # 不包含调试信息
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,                # 使用 UPX 压缩减小体积
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,            # 显示控制台窗口（方便查看日志）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,              # UPX 压缩
    upx_exclude=[],
    name='fastapi-backend',  # 输出目录名
)
