"""
配置加载器 —— YAML 配置解析、Prompt 模板加载、JSON Schema 动态导入

关键依赖：
  - PyYAML (MIT License) - YAML 配置文件解析
  - python-dotenv (BSD License) - .env 环境变量加载
  - importlib - 动态导入 format 模块
"""

import importlib
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, Any
import yaml  # YAML 解析库 (MIT License)
from dotenv import load_dotenv  # 环境变量加载 (BSD License)


def _get_project_root() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent.parent


PROJECT_ROOT = _get_project_root()
CONFIG_PATH = PROJECT_ROOT / "config.yaml"

GLOBAL_CONFIG: Dict[str, Any] = {}

load_dotenv()


def _read_config_file() -> Dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


def reload_config() -> Dict[str, Any]:
    """重新加载 config.yaml 配置文件，更新全局配置缓存"""
    global GLOBAL_CONFIG
    GLOBAL_CONFIG = _read_config_file()
    return GLOBAL_CONFIG


def get_config() -> Dict[str, Any]:
    """获取全局配置（懒加载，首次调用时自动读取 config.yaml）"""
    if not GLOBAL_CONFIG:
        reload_config()
    return GLOBAL_CONFIG


def load_prompt(prompt_name: str) -> str:
    """从 src/prompts/{name}_prompt.md 加载 System Prompt 模板"""
    prompt_path = PROJECT_ROOT / "src" / "prompts" / f"{prompt_name}_prompt.md"
    with prompt_path.open("r", encoding="utf-8") as f:
        return f.read()


def load_format(format_name: str) -> ModuleType:
    """动态导入 src/formats/{name}_format.py 模块，获取 JSON Schema 响应格式定义"""
    return importlib.import_module(f"src.formats.{format_name}_format")


reload_config()
