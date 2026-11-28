"""Write a render-only diagnostic that keeps the same footprint, palette, and camera."""
import argparse
import gzip
import json
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('detail',type=Path)
p.add_argument('baseline',type=Path)
a=p.parse_args()
src=gzip.decompress(a.detail.read_bytes()) if a.detail.suffix=='.gz' else a.detail.read_bytes()
d=json.loads(src)
d['terrainPaletteRange']=[min(map(min,d['terrain'])),max(map(max,d['terrain']))]
d['terrain']=d['terrainBaseline']
a.baseline.parent.mkdir(parents=True,exist_ok=True)
a.baseline.write_text(json.dumps(d,separators=(',',':'))+'\n')
