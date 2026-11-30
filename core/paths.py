import sys
from pathlib import Path

def get_app_dir():
    """
    Return the application directory
    Works both in development and after PyInstaller build"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent.parent

def get_data_path(*parts):
    """
    Return an absolute path inside the data directory"""
    data_dir = get_app_dir() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    return data_dir.joinpath(*parts)
