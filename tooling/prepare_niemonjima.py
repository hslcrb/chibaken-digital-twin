"""Record reference coordinates from GSI maps; do not ship any reference raster."""
import argparse
import json
from hashlib import sha256
from math import atan, cos, pi, radians, sinh
from pathlib import Path
from coast_math import R

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = (58272, 25941)
ZOOM = 16
# Coordinates in the NW-origin 2×2 GSI standard mosaic.
# Closed main-island coastal contour, excluding isolated offshore pinnacles.
ISLAND = [(270,79),(264,88),(249,94),(237,95),(241,108),(252,117),(250,134),
          (260,146),(277,147),(282,155),(274,163),(287,170),(300,180),
          (290,181),(276,170),(264,167),(247,160),(234,161),(231,173),(240,184),
          (233,191),(247,193),(247,201),(258,205),(278,208),(294,211),(306,208),
          (314,219),(325,221),(333,216),(341,209),(355,215),(359,207),(370,200),
          (377,189),(373,176),(362,166),(361,155),(370,149),(360,139),(352,130),
          (337,121),(322,113),(313,110),(302,102),(287,102),(280,92)]
# Discrete wave-cut rock ledges and harbor arms visible on the map.
REEFS = [
 [(367,219),(372,204),(383,200),(397,203),(407,211),(408,222),(414,230),(413,240),(401,246),(392,242),(385,248),(378,244),(376,232)],
 [(379,172),(390,171),(399,177),(404,188),(394,190),(386,184)],
 [(374,319),(380,309),(392,304),(411,312),(420,324),(435,329),(427,339),(408,337),(392,329)],
 [(458,247),(464,241),(476,245),(484,254),(489,268),(483,279),(470,276),(464,265)],
]
ARMS = [[(141,169),(156,175),(191,165),(210,157),(220,136),(220,128)],
        [(207,171),(207,191),(204,204)]]
# Mainland shore reference aids decorative water tint; it is not a footpath survey.
MAINLAND = [(3,118),(19,120),(43,133),(65,136),(92,147),(116,153),(129,152),
            (141,139),(155,135),(175,133),(190,125),(204,109),(215,91),(223,74),(230,59)]
LANDING = [(266,86),(273,76),(276,65)]  # chart-visible landing alignment only

def main(tile_dir):
    data_path = ROOT / 'blender/coast/niemonjima-terrain.json'
    model = json.loads(data_path.read_text())
    site = model['site']
    def local(x, y):
        a,b = ORIGIN
        k = 256 * 2**ZOOM
        lon = (a*256+x+.5)/k*360-180
        lat = atan(sinh(pi-(b*256+y+.5)/k*2*pi))*180/pi
        return [round(R*radians(lon-site['longitude'])*cos(radians(site['latitude'])),2),
                round(R*radians(lat-site['latitude']),2)]
    sources = []
    for x in (58272,58273):
        for y in (25941,25942):
            raw = (tile_dir / f'std-{x}-{y}.png').read_bytes()
            sources.append({'url':f'https://cyberjapandata.gsi.go.jp/xyz/std/{ZOOM}/{x}/{y}.png',
                            'sha256':sha256(raw).hexdigest()})
            ortho = tile_dir/f'seamlessphoto-{x}-{y}.jpg'
            if ortho.is_file():
                sources.append({'url':f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{ZOOM}/{x}/{y}.jpg',
                                'sha256':sha256(ortho.read_bytes()).hexdigest()})
    to_local = lambda seq: [local(*p) for p in seq]
    model.update(island=to_local(ISLAND), reefs=[to_local(p) for p in REEFS],
                 harborArms=[to_local(p) for p in ARMS], mainlandShore=to_local(MAINLAND),
                 publicLanding=to_local(LANDING))
    model['provenance']['shoreStudy'] = {
        'sourceTiles': sources,
        'method':'Manual plan traces from the GSI map; selected reefs only, no source image pixels redistributed',
    }
    data_path.write_text(json.dumps(model,ensure_ascii=False,separators=(',', ':'))+'\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('tiles',type=Path)
    main(parser.parse_args().tiles)
