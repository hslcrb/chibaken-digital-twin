"""공식 GSI DEM RGB 및 지역 데카르트 좌표. No network or Blender dependency."""
from math import asinh, cos, floor, pi, radians, tan

ORIGIN = (140.3, 35.5)
EARTH_RADIUS = 6371008.8

def meters(lon, lat):
    return (EARTH_RADIUS * cos(radians(ORIGIN[1])) * radians(lon - ORIGIN[0]),
            EARTH_RADIUS * radians(lat - ORIGIN[1]))

def tile_pixel(lon, lat, zoom):
    n = 256 * 2**zoom
    return floor((lon+180)/360*n), floor((1-asinh(tan(radians(lat)))/pi)/2*n)

def decode(rgb):
    r,g,b = rgb
    value = (r<<16) | (g<<8) | b
    if value == 0x800000:
        return None
    return (value-0x1000000 if value > 0x800000 else value)/100
