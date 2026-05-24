import importlib
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, Any
import yaml
from dotenv import load_dotenv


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
    global GLOBAL_CONFIG
    GLOBAL_CONFIG = _read_config_file()
    return GLOBAL_CONFIG


def get_config() -> Dict[str, Any]:
    if not GLOBAL_CONFIG:
        reload_config()
    return GLOBAL_CONFIG


def load_prompt(prompt_name: str) -> str:
    prompt_path = PROJECT_ROOT / "src" / "prompts" / f"{prompt_name}_prompt.md"
    with prompt_path.open("r", encoding="utf-8") as f:
        return f.read()


def load_format(format_name: str) -> ModuleType:
    return importlib.import_module(f"src.formats.{format_name}_format")


reload_config()
