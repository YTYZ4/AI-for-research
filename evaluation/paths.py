"""查旧批次时，把当时的文件名对应到现在的路径。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def current_path(path):
    mapping = json.loads((ROOT / 'docs/paths.json').read_text())
    return mapping.get(str(path), str(path))
