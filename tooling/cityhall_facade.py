"""Clip inferred facade strips to surveyed LoD2 triangles, never to a new proxy box."""
NORMALS={'southwest':(-.7706,-.6373),'southeast':(.6373,-.7706)}


def selected_side(normal):
    if abs(normal[2])>.02:
        return None
    return next((side for side,(x,y) in NORMALS.items()
                 if x*normal[0]+y*normal[1]>.997),None)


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
