from pathlib import Path

def get_path():
    p = Path(__file__).resolve()
    return p.parent.parent