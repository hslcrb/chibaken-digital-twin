"""Build lightweight railway ribbons and station glyphs in the Blender atlas."""
from math import atan2, cos, ceil, hypot, pi, sin

def make_rail_geometry(data, xy, altitude):
    """Shared ribbon edges bridge joints; elevations are terrain, not railbed heights."""
    ribbons, ribbon_faces = [], []
    for feature in data['routes']:
        for part in feature['parts']:
            points = []
            for a, b in zip(part, part[1:]):
                n = max(1, ceil(hypot(b[0]-a[0], b[1]-a[1]) / .0018))
                points.extend(tuple(x+(y-x)*i/n for x,y in zip(a,b)) for i in range(n))
            if len(part) >= 2:
                points.append(part[-1])
            projecting = [(xy(*p), altitude(*p)+.18) for p in points]
            start = len(ribbons)
            for i, ((x,y), z) in enumerate(projecting):
                (before,_),(after,_) = projecting[max(0,i-1)],projecting[min(len(projecting)-1,i+1)]
                a = atan2(after[1]-before[1], after[0]-before[0]) + pi/2
                dx,dy = .084*cos(a), .084*sin(a)
                ribbons.extend([(x+dx,y+dy,z),(x-dx,y-dy,z)])
                if i:
                    k = start + 2*i
                    ribbon_faces.append((k-2,k-1,k+1,k))
    stations, station_faces = [], []
    occupied = set()
    for feature in data['stations']:
        points = max(feature['parts'], key=len, default=[])
        if len(points) < 2:
            continue
        a, b = points[len(points)//2-1:len(points)//2+1]
        point = [(x+y)/2 for x,y in zip(a,b)]
        x,y = xy(*point)
        cell = (round(x/.13),round(y/.13))
        if cell in occupied:
            continue
        occupied.add(cell)
        z = altitude(*point)+.22
        start = len(stations)
        stations.extend((x+.105*cos(theta*pi/3),y+.105*sin(theta*pi/3),z) for theta in range(6))
        station_faces.append(tuple(range(start,start+6)))
    return (ribbons,ribbon_faces),(stations,station_faces)
