"""Small, deterministic math shared by preparation, Blender and tests."""
from math import floor, sin, cos

def grid_xy(affine, lon, lat):
    return floor((lon-affine[0])/affine[1]), floor((lat-affine[3])/affine[5])

def blend(value, ramp):
    if value <= ramp[0][0]: return ramp[0][1]
    for (a,c),(b,d) in zip(ramp,ramp[1:]):
        if value<=b:
            t=(value-a)/(b-a)
            return tuple(x*(1-t)+y*t for x,y in zip(c,d))
    return ramp[-1][1]

def depth_color(depth, shore_km):
    # Stylized algebra, not remotely sensed ocean color or turbidity.
    ramp=[(0,(.080,.394,.369)),(8,(.050,.271,.282)),(28,(.031,.199,.243)),
          (95,(.018,.111,.194)),(300,(.014,.071,.143)),(850,(.009,.043,.090)),(2600,(.006,.025,.063))]
    c=blend(-depth,ramp)
    t=max(0,1-shore_km/3)*max(0,1+depth/34)
    return tuple(a+(b-a)*t*.46 for a,b in zip(c,(.162,.498,.467)))

def surface_z(x,y):
    # z is in model km. These small ripples are purely decorative.
    return -.055 + .007*sin(.78*x+.94*y) + .005*sin(1.06*y-.37*x)

BATH_EXAGGERATION=2.5
