"""Clip inferred facade strips to surveyed LoD2 triangles, never to a new proxy box."""
NORMALS={'southwest':(-.7706,-.6373),'southeast':(.6373,-.7706),'northeast':(.7706,.6373)}


def selected_side(normal):
    if abs(normal[2])>.02:
        return None
    return next((side for side,(x,y) in NORMALS.items()
                 if x*normal[0]+y*normal[1]>.997),None)


def northeast_glass(plane_distance):
    """A-19 north-east high wing: 9 ribbon rows with 3 deeper bays per row.

    Reprojected visual proportions in metres, not installed glazing dimensions.
    The negative plane distance denotes the CityGML high wing, not its setbacks.
    """
    if abs(plane_distance + 382.65) > .16:
        return
    for level in range(9):
        # A-19 uses 4,100 mm intervals above 3FL; offset tracks the LoD2 base.
        z = 14.45 + level * 4.10
        yield (384.90, 480.35, z + 2.70, z + 3.66)
        for lo,hi in ((384.9,396.30),(425.60,432.90),(465.10,480.35)):
            yield (lo, hi, z + 1.12, z + 2.70)



def clip_to_triangle(triangle: list, bounds: tuple):
    """Polygon intersection in local facade coordinates (along wall, elevation)."""
    x0,x1,y0,y1=bounds
    poly=list(triangle)
    for axis, limit, sign in [(0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)]:
        next_poly=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            v=(a[axis]-limit)*sign
            w=(b[axis]-limit)*sign
            if v>=0:
                next_poly.append(a)
            if (v>=0)!=(w>=0):
                q=v/(v-w)
                p=[a[i]+q*(b[i]-a[i]) for i in range(2)]
                p[axis]=limit
                next_poly.append(tuple(p))
        poly=next_poly
        if len(poly)<3:
            return []
    return poly
