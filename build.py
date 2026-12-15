from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
def get(x):return Path(x).read_text()
Path('PeriLab.html').write_text(get('interface.html').replace('/*ENGINE*/','const MODELS='+get('models.json')+';\n'+get('engine.js')))
Path('index.html').write_bytes(Path('PeriLab.html').read_bytes())
