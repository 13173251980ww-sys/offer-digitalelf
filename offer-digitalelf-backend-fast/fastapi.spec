# -*- mode: python ; coding: utf-8 -*-
import sys
import glob as _glob
from pathlib import Path
from PyInstaller.utils.hooks import collect_dynamic_libs, collect_submodules

block_cipher = None

prompts_dir = Path('src/prompts')
prompts_datas = [(str(p), str(p.parent)) for p in prompts_dir.glob('*.md')]

# Collect OpenCV binaries and submodules (needed for camera: cv2.VideoCapture)
_cv2_binaries = collect_dynamic_libs('cv2')
_cv2_hidden = collect_submodules('cv2')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[*_cv2_binaries],
    datas=[
        ('config.yaml', '.'),
        *prompts_datas,
    ],
    hiddenimports=[
        *_cv2_hidden,
        # Dynamic format imports (loaded via importlib.import_module)
        'src.formats',
        'src.formats.resume_parse_format',
        'src.formats.question_generate_format',
        'src.formats.score_analyze_format',
        'src.formats.follow_up_format',
        'src.formats.emotion_analyze_format',
        'src.formats.resume_optimize_format',
        'src.formats.job_search_format',
        'src.formats.final_report_format',
        # Package init modules
        'src',
        'src.agents',
        'src.services',
        'src.graph',
        'src.utils',
        'src.prompts',
        # Agents
        'src.agents.agent',
        'src.agents.resume_parse_agent',
        'src.agents.question_generate_agent',
        'src.agents.score_analyze_agent',
        'src.agents.follow_up_agent',
        'src.agents.emotion_analyze_agent',
        'src.agents.final_report_agent',
        'src.agents.resume_optimize_agent',
        'src.agents.job_search_agent',
        # Third-party submodules
        'langgraph.checkpoint.memory',
        'langchain_community.chat_models.tongyi',
        'numpy',
        'numpy._core',
        'numpy._core.multiarray',
        'websocket',
        'websocket._core',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'unittest',
        'test',
        'pytest',
        'setuptools',
        'pip',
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
    name='fastapi-backend',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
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
    upx=True,
    upx_exclude=[],
    name='fastapi-backend',
)
