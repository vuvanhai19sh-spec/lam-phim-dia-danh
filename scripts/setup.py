"""python scripts/setup.py : writes the path of the Python with torch (config.json, "venv") where the gate reads it"""
import json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;c=json.loads((R/'config.json').read_text(encoding='utf8'));(R/'qc/local').mkdir(exist_ok=True);(R/'qc/local/python.txt').write_text(c['venv'],encoding='utf8')
print('venv',Path(c['venv']).exists(),'| tts code',Path(c['tts_code']).exists(),'| tts model',Path(c['tts_model']).exists())
