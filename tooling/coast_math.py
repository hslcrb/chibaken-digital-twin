from math import radians, cos, pi
R=6371008.8
def grid_extent(lon,lat,half_m,count):
    if count<3 or count%2==0 or half_m<1:raise ValueError('Choose odd grid count and positive radius.')
    offsets=[(i-count//2)*half_m/(count//2) for i in range(count)]
    meters_degree=R*pi/180
    return ([lon+i/(meters_degree*cos(radians(lat))) for i in offsets],
            [lat+i/meters_degree for i in offsets])

def validate(field):
    if len(field)!=len(field[0]) or any(len(row)!=len(field) for row in field):raise ValueError('Bad square shape')
    center=field[len(field)//2][len(field)//2]
    if center is None or center<1 or center>150:raise ValueError('Authority coordinate is not supported by coastal terrain.')
    wet=sum(v is None for r in field for v in r)
    if not 0<wet<len(field)**2:raise ValueError('Study must expose both measured land and coastal gaps.')
    return center
