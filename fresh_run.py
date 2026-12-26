"""Prepare a clean car-six workspace for another round. No agent content is copied."""
from pathlib import Path
import argparse
import shutil
from check import EXT, ROOT

def create(parent):
    path = Path(parent).resolve() / 'car-six'
    path.mkdir(parents=True, exist_ok=False)
    for name in ('check.py','preview.py','compiler.py','brief.txt','PROMPTS.md'):
        shutil.copyfile(ROOT/name,path/name)
    shutil.copytree(ROOT/'templates',path/'templates')
    for lang,ext in EXT.items():
        d=path/lang
        d.mkdir()
        shutil.copyfile(ROOT/lang/'GUIDE.txt',d/'GUIDE.txt')
        (d/('car.'+ext)).touch()
    shutil.copyfile(ROOT/'blood/package.blood', path/'blood/package.blood')
    return path

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent',type=Path,help='A workspace with no existing car-six directory')
    print(create(parser.parse_args().parent))
