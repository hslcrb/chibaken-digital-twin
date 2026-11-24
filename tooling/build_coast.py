"""Model the measured-height exterior and site terrain in metres."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tooling'))
from coast_math import validate
import katakai
import byobugaura
import niemonjima
import tateyama
import porttower_facade as glazing
args=argparse.ArgumentParser()
args.add_argument('--site',choices=('inubosaki','sunosaki','futtsu','porttower','katakai','byobugaura','niemonjima','tateyama'),required=True)
args=args.parse_args(sys.argv[sys.argv.index('--')+1:])
site=args.site
model=json.loads((ROOT/'blender/coast'/f'{site}-terrain.json').read_text())
ground=validate(model['cells'])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name=model['site']['ja']
scene.unit_settings.system='METRIC'
scene['site reference']=model['site']['source']
scene['terrain source']='GSI DEM5A + DEM10B z14, 12m sampling; ESA WorldCover 2021 for land colors'
scene['study extent m']=model['radiusM']*2
scene['model provenance']=('Reference point + published shell dimensions; plaza and facade detailing are interpreted.' if site=='porttower' else 'Official position + recorded tower height; exterior dimensions beyond that are inferred.')
root=scene.collection
terrain=bpy.data.collections.new('01 DEM coastal landscape');root.children.link(terrain)
if site=='katakai':
    scene['terrain source']='GSI DEM5A/DEM10B z14; shoreline traced from GSI standard tiles and checked against orthophotos'
    scene['model provenance']='Field elevations + traced coastline; interpreted materials and surf. Not bathymetry.'
if site=='byobugaura':
    scene['terrain source']='GSI DEM5A at z15 sampled in 8m steps; GSI standard-map and orthophoto reference.'
    scene['model provenance']='Measured land heights. Image-inspired geological patterns are not surveyed strata boundaries.'
if site=='niemonjima':
    scene['terrain source']='GSI DEM5A/DEM10B z15; GSI standard map shoreline and harbor traces.'
    scene['model provenance']='Measured land only. Visual rock ledges and water are separate from DEM and are not navigation data.'
if site=='tateyama':
    scene['terrain source']='GSI DEM5A z15 resampled every 8m; GSI standard map and aerial trace at z16.'
    scene['model provenance']='Measured land, mapped pier in plan, approximated public exterior and water without bathymetry.'
towers=bpy.data.collections.new('02 Landmark exterior study');root.children.link(towers)
studio=bpy.data.collections.new('99 Lighting & review cameras');root.children.link(studio)

def mater(name,rgb,roughness,metallic=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1)
    m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF')
    n.inputs['Base Color'].default_value=(*rgb,1)
    n.inputs['Roughness'].default_value=roughness;n.inputs['Metallic'].default_value=metallic
    return m
white=mater('Light masonry',(.82,.81,.73),.65)
trim=mater('Exterior painted trim',(.90,.89,.83),.54)
glass=mater('Lantern blue-gray glazing',(.095,.215,.251),.23,.26)
dark=mater('Painted iron door',(.054,.086,.090),.46,.16)
patina=mater('Roof patina',(.435,.477,.454),.42,.21)
stone=mater('Stone plinth',(.25,.26,.22),.82)
deck=mater('Exposed concrete decks',(.50,.47,.40),.80)

def mesh(name,vertices,faces,material,collection):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces);data.update()
    item=bpy.data.objects.new(name,data);collection.objects.link(item)
    item.data.materials.append(material)
    return item

def batched(name,collection,material):
    geometry=[[],[]]
    def add(v,f):
        k=len(geometry[0]);geometry[0].extend(v);geometry[1].extend(tuple(k+i for i in a) for a in f)
    def finish():
        return mesh(name,*geometry,material,collection)
    return add,finish
adds={};finishes={}
for m in [white,trim,glass,dark,patina,stone,deck]:
    add,finish=batched(m.name,towers,m);adds[m.name]=add;finishes[m.name]=finish

def mesh_to_mat(v,f,m):
    adds[m.name](v,f)

def lathe(profile,m,x=0,y=0,n=50):
    # The bottom of the tower is exactly the measured DEM sample.
    verts=[(x+r*math.cos(i*2*math.pi/n),y+r*math.sin(i*2*math.pi/n),ground+z) for z,r in profile for i in range(n)]
    faces=[tuple(reversed(range(n)))]
    for j in range(len(profile)-1):
        for i in range(n):
            q=(i+1)%n;k=j*n
            faces.append((k+i,k+q,k+n+q,k+n+i))
    faces.append(tuple((len(profile)-1)*n+i for i in range(n)))
    mesh_to_mat(verts,faces,m)

def oriented_box(x,y,z,dx,dy,dz,m,heading=0):
    c,s=math.cos(heading),math.sin(heading)
    p=[(x+(i-.5)*dx*c-(j-.5)*dy*s,y+(i-.5)*dx*s+(j-.5)*dy*c,ground+z+k*dz) for k in (0,1) for j in (0,1) for i in (0,1)]
    mesh_to_mat(p,[(0,2,3,1),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6),(4,5,7,6)],m)

def radial_box(angle,r,z,d0,d1,d2,m):
    oriented_box(math.cos(angle)*r,math.sin(angle)*r,z,d0,d1,d2,m,angle)
def crown(z,radius):
    lathe([(z,radius-.12),(z+.18,radius),(z+.65,radius),(z+.73,radius-.105)],trim)
def rail(z,radius,count=30):
    for k in range(count):
        radial_box(k*math.tau/count,radius,z,.045,.045,1.1,trim)
    for h in [z+.52,z+1.06]:
        nr=64
        vs=[(r*math.cos(i*math.tau/nr),r*math.sin(i*math.tau/nr),ground+h+k*.045)
            for k in (0,1) for r in [radius-.027,radius+.027] for i in range(nr)]
        fs=[]
        for i in range(nr):
            j=(i+1)%nr
            fs.extend([(i,j,j+nr,i+nr),(i+nr,j+nr,j+nr*3,i+nr*3),
                       (i+nr*3,j+nr*3,j+nr*2,i+nr*2),(i+nr*2,j+nr*2,j,i)])
        mesh_to_mat(vs,fs,trim)

if site=='inubosaki':
    lathe([(0,4.9),(.2,4.9),(.45,4.62),(1.05,4.62)],stone)
    lathe([(.3,4.47),(.78,4.45),(5.,4.16),(15,3.6),(23.7,3.09),(24.33,3.0)],white)
    crown(23.82,3.74)
    lathe([(24.55,3.22),(25.07,2.92),(25.45,2.75)],trim)
    rail(24.56,3.54)
    lathe([(25.40,2.52),(25.68,2.47),(28.98,2.34)],glass,n=48)
    for i in range(14):
        radial_box(i*math.tau/14,2.42,25.51,.12,.13,3.48,trim)
    crown(28.76,2.62)
    lathe([(29.35,2.54),(29.52,2.48),(29.96,2.),(30.37,1.24),(30.62,.63),(30.78,.16),(31,.09)],patina)
    radial_box(math.radians(-65),4.42,.53,.19,1.62,2.89,dark)
    for j,a in [(7.6,-34),(12.5,56),(16.2,170),(21.2,-118)]:
        radial_box(math.radians(a),4.17-(j-5)*.063,j,.14,.71,1.20,glass)
elif site=='sunosaki':
    lathe([(0,3.1),(.27,3.05),(2.5,2.85),(8.98,2.67),(9.5,2.61)],white)
    for i in range(28):
        radial_box(i*math.tau/28,2.68,8.65,.47,.28,.82,trim)
    crown(9.12,3.4)
    rail(9.88,3.22,count=24)
    lathe([(9.65,2.31),(10.10,2.15),(12.93,2.06)],glass,n=48)
    for i in range(12):radial_box(i*math.tau/12,2.12,9.78,.1,.11,3.33,trim)
    crown(12.76,2.3)
    lathe([(13.31,2.2),(13.5,2.12),(14.21,1.67),(14.61,.73),(14.81,.25),(15,.09)],trim)
    radial_box(math.radians(-74),3.02,.39,.17,1.10,2.2,dark)
    oriented_box(-4.35,1.17,0,7.4,4.25,3.22,white,.19)
    oriented_box(-4.35,1.17,3.17,7.6,4.43,.34,trim,.19)
    oriented_box(-5.5,-.8,.86,1.04,.16,1.13,glass,.19)

if site=='futtsu':
    # Chiba Prefecture records 36 square 7 m decks and a top deck at 21.8 m.
    # This is a readable approximated lattice, not a reconstruction of construction plans.
    # Northmost support at (0,0) is the published fishery boundary survey point.
    decks=[
      (3.2,[(0,0),(-1,-1),(0,-1),(1,-1),(-2,-2),(-1,-2),(0,-2),(1,-2),(2,-2),(-1,-3),(0,-3),(1,-3)]),
      (6.7,[(0,-1),(-2,-2),(-1,-2),(0,-2),(1,-2),(2,-2),(-1,-3),(0,-3),(1,-3)]),
      (10.1,[(-1,-1),(0,-1),(1,-1),(-1,-2),(0,-2),(1,-2),(0,-3),(1,-3)]),
      (13.8,[(0,-1),(-1,-2),(0,-2),(1,-2)]),
      (17.1,[(-1,-2),(0,-2)]),
      (21.8,[(0,-2)]),
    ]
    assert sum(len(p) for _,p in decks)==36
    pitch=7.25
    def xy(i,j):
        # Offset rotation is a visual interpretation of the aerial reference.
        x=i*pitch;y=j*pitch; phi=.17
        return x*math.cos(phi)-y*math.sin(phi),x*math.sin(phi)+y*math.cos(phi)
    pier={}
    for z,points in decks:
        for i,j in points:
            x,y=xy(i,j);phi=.17
            oriented_box(x,y,z-.43,7.,7.,.43,deck,phi)
            pier[(i,j)]=max(z,pier.get((i,j),0))
            # Segment railings with consistent deck footprint and modeled deck edges.
            for k in range(4):
                a=phi+math.pi*k/2
                cx,cy=x+3.41*math.cos(a),y+3.41*math.sin(a)
                for q in [-2.64,-1.33,0,1.33,2.64]:
                    oriented_box(cx-q*math.sin(a),cy+q*math.cos(a),z,.07,.07,.96,trim,a)
                for top in [z+.43,z+.94]:
                    oriented_box(cx,cy,top,.055,6.8,.058,trim,a)
            oriented_box(x,y,z-.72,1.38,1.38,.30,white,phi)
    for (i,j),z in pier.items():
        x,y=xy(i,j)
        oriented_box(x,y,0,1.66,1.66,.25,stone,.17)
        oriented_box(x,y,.14,1.1,1.1,z-.57,white,.17)
    # Three visible zigzag flights show the external circulation vocabulary only.
    # No claim about visitor access, exact rises, or traversable collision geometry.
    for a,b,z0,z1 in [((-2,-2),(-1,-2),0,3.2),((-1,-3),(0,-3),3.2,6.7),
                       ((1,-2),(1,-1),6.7,10.1),((1,-2),(0,-2),10.1,13.8),
                       ((0,-1),(-1,-2),13.8,17.1),((-1,-2),(0,-2),17.1,21.8)]:
        ax,ay=xy(*a);bx,by=xy(*b);psi=math.atan2(by-ay,bx-ax)
        count=round((z1-z0)/.18)
        for k in range(count):
            t=(k+.5)/count
            oriented_box(ax+(bx-ax)*t,ay+(by-ay)*t,z0+(z1-z0)*t,.45,1.30,.105,patina,psi)

if site=='porttower':
    # 외피 제원과 유리 모듈은 운영사 자료, 줄눈과 부분 조각은 추정.
    # Operator dimensions + glass modules; seams and partial edge panes are inferred.
    EW,NS=15.12,26.18
    diamond=[(EW/2,0),(0,NS/2),(-EW/2,0),(0,-NS/2)]
    def shell(pts,z0,z1,material):
        v=[(x,y,ground+h) for h in (z0,z1) for x,y in pts]
        n=len(pts);f=[tuple(reversed(range(n)))]
        f.extend([(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)])
        f.append(tuple(range(n,n*2)));mesh_to_mat(v,f,material)
    shell([(x*.989,y*.989) for x,y in diamond],0,125.15,dark)
    shell(diamond,124.63,125.15,trim)
    # Each panel rests in the real facade plane. No opaque cube is placed in
    # front of it; joints reveal the inset core and finish behind the glass.
    panel_v=[];panel_f=[];panel_c=[]
    cladding_bottom,cladding_top=.42,124.63
    rows=glazing.spans(cladding_top-cladding_bottom,glazing.GLASS_HEIGHT,.022)
    for side,(a,b) in enumerate(zip(diamond,diamond[1:]+diamond[:1])):
        side_len=math.dist(a,b)
        columns=glazing.spans(side_len,glazing.GLASS_WIDTH,.028)
        def facade_point(x,z):
            t=x/side_len
            return a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t,ground+cladding_bottom+z
        for j,(z0,z1) in enumerate(rows):
            for i,(x0,x1) in enumerate(columns):
                k=len(panel_v)
                panel_v.extend([facade_point(x0,z0),facade_point(x1,z0),facade_point(x1,z1),facade_point(x0,z1)])
                panel_f.append((k,k+1,k+2,k+3))
                # A subtle pane-to-pane shift, not a fake reflected stripe.
                # Sky reflection is prescribed separately in the web material.
                q=((j*13+i*17+side*5)%19)/19-.5
                observation=1.10 if 104.5 <= cladding_bottom+(z0+z1)/2 <= 115.0 else 1
                panel_c.extend([(observation*(.118+q*.029),observation*(.246+q*.037),observation*(.288+q*.051))]*4)
    # Visitor plaza uses a photographed triangular outline as a motif, not a surveyed parcel.
    plaza=mater('Port park plaza · interpreted',(0.46,.43,.39),.88)
    v=[(x,y,ground+.06) for x,y in [(-19,-11),(29,-34),(18,28),(-21,21)]]
    plaza_obj=mesh(plaza.name,v,[(0,1,2,3)],plaza,towers)
    plaza_obj['scope']='Interpretive exterior paving, not surveyed'
    # Public pavilion masses reflect the scale of the base; footprints are interpretation.
    oriented_box(5,2,0,43,34,4.55,white,.04)
    oriented_box(15,-16,.1,22,15,4.1,white,.04)
    oriented_box(5,2,4.45,43.65,34.65,.29,stone,.04)
    oriented_box(15,-16,4.05,22.5,15.5,.25,stone,.04)
    oriented_box(5,-15.12,.55,23,.48,3.15,glass,.04)
    for x in range(-7,18,3):
        oriented_box(x,-15.28,.45,.18,.60,3.5,trim,.04)
    shell([(x*.92,y*.92) for x,y in diamond],124.4,125.15,trim)
    lathe([(125.15,1.2),(125.6,1.2),(126.1,.36),(134.2,.18),(137.25,.07)],patina,n=16)
    for z in (128.3,130.1,132.1):
        oriented_box(-1.05,0,z,2.1,.085,.08,patina)
        oriented_box(0,-.73,z,.085,1.46,.08,patina)

for name,finish in finishes.items():
    if site in ('katakai','byobugaura','niemonjima','tateyama'):continue
    if site=='porttower' and name==deck.name:continue
    if site=='sunosaki' and name in [patina.name,stone.name]:continue
    if site=='futtsu' and name in [glass.name,dark.name]:continue
    if site!='futtsu' and name==deck.name:continue
    item=finish()
    if name==deck.name:
        item['deck_count']=36;item['deck_side_m']=7.;item['top_floor_m']=21.8;item['anchor_role']='official north support'
        item['position_reference']=model['site']['positionSource']
    item['landmark']=site
    for p in item.data.polygons:p.use_smooth=(len(p.vertices)<=4 and abs(p.normal.z)<.88)
    item['source']=model['site']['source']
    item['tower_height_m']=model['site']['heightM']

def colored_mesh(name,v,f,c,rough,collection=terrain):
    m=mater(name,(1,1,1),rough)
    nt=m.node_tree;n=nt.nodes.new('ShaderNodeVertexColor');n.layer_name='Col';nt.links.new(n.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    obj=mesh(name,v,f,m,collection);attr=obj.data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='POINT')
    for dst,rgb in zip(attr.data,c,strict=True):dst.color=(*rgb,1)
    for poly in obj.data.polygons:poly.use_smooth=True
    return obj
if site=='porttower':
    facade=colored_mesh('Half-mirror glazing study',panel_v,panel_f,panel_c,.17,towers)
    facade.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.58
    facade['landmark']=site
    facade['tower_height_m']=125.15
    facade['published_tip_height_m']=137.25
    facade['facade_study_panels']=len(panel_f)
    facade['published_panes']=glazing.PUBLISHED_COUNT
    facade['published_pane_width_m']=glazing.GLASS_WIDTH
    facade['published_pane_height_m']=glazing.GLASS_HEIGHT
    facade['glazing_source']=glazing.SOURCE
    facade['pane_layout']='full-scale regular pane module; edge cuts, seams and band placement inferred; not as built'
    facade['ew_m']=15.12
    facade['ns_m']=26.18
    facade['source']=model['site']['source']
cells=model['cells'];n=model['gridN'];radius=model['radiusM'];step=radius*2/(n-1)
palette={
  10:(.075,.154,.073), # Trees.
  20:(.18,.245,.076), 30:(.13,.235,.10), 40:(.286,.31,.134),
  50:(.267,.285,.276), # Built-up, not textured building footprints.
  60:(.37,.323,.247), 80:(.246,.301,.23), 90:(.236,.301,.127),
  95:(.108,.203,.12), 100:(.192,.239,.119),
}
cover=model.get('cover')
# Do not stretch or visually amplify DEM or tower within a close-up scene.
lv=[];lc=[];ler={};land_faces=[]
for j,row in enumerate(cells):
    for i,alt in enumerate(row):
        if alt is None:continue
        x=i*step-radius;y=j*step-radius
        ler[(i,j)]=len(lv);lv.append((x,y,alt))
        if site=='katakai':
            lc.append(katakai.ground_color(model,x,y,alt));continue
        neighbor=[cells[max(0,min(n-1,j+dy))][max(0,min(n-1,i+dx))] for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]]
        slope=max([abs(k-alt)/step for k in neighbor if k is not None]+[0])
        if site=='byobugaura':
            lc.append(byobugaura.ground_color(model,x,y,alt,slope));continue
        if site=='niemonjima':
            lc.append(niemonjima.ground_color(model,x,y,alt,slope));continue
        if site=='tateyama':
            lc.append(tateyama.ground_color(model,x,y,alt));continue
        ridge=.5+.5*math.sin(x*.087+y*.132)*math.sin(y*.095-x*.046)
        sand=max(0,1-alt/10)
        cliff=max(0,min(1,(slope-.25)*1.4))
        klass=cover[j][i] if cover else None
        g=tuple(c*(.9+.14*ridge) for c in palette.get(klass,(.138,.254,.117)))
        rock=(.265,.246,.183)
        base=tuple(a+(b-a)*cliff for a,b in zip(g,rock))
        lc.append(tuple(a+(b-a)*sand*(.12 if klass in (10,50) else .4) for a,b in zip(base,(.39,.33,.217))))
for j in range(n-1):
    for i in range(n-1):
        ns=[ler[e] for e in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)] if e in ler]
        if len(ns)>=3:land_faces.append(ns)
relief=colored_mesh('Measured coastal terrain',lv,land_faces,lc,.96)
relief['sample_count']=len(lv)
relief['landmark']=site
# A generated plane under and beyond the DEM study window; not a bathymetric source.
# The footprint mask is the land mesh, not the procedural color.
if site=='katakai':
    katakai.build(model,colored_mesh)
elif site=='byobugaura':
    byobugaura.apply_rock(model,relief)
    byobugaura.build(model,colored_mesh)
elif site=='niemonjima':
    niemonjima.build(model,colored_mesh)
elif site=='tateyama':
    tateyama.build(model,colored_mesh)
else:
    wv=[];wc=[];wf=[];side=116;edge=1500
    for j in range(side):
        y=-edge+j*2*edge/(side-1)
        for i in range(side):
            x=-edge+i*2*edge/(side-1)
            ripple=.18*math.sin(x*.068+y*.092)+.08*math.sin(y*.17-x*.034)
            wv.append((x,y,-.55+ripple))
            k=.5+.5*math.sin(x*.010+y*.018)*math.sin(y*.019-x*.009)
            wc.append((.015+.011*k,.104+.047*k,.137+.038*k))
    for j in range(side-1):
        for i in range(side-1):
            idx=j*side+i
            wf.append((idx,idx+1,idx+side+1,idx+side))
    water=colored_mesh('Illustrative surface water',wv,wf,wc,.38)
    water['scope']='Decorative · no tides/swell prediction'
world=bpy.data.worlds.new('Marine sky');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.20,.36,.49,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.63
def track(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,pos,target,scale):
    d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale;d.clip_end=4400
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;track(o,target);return o
d=bpy.data.lights.new('Afternoon sun','SUN');d.energy=2.8;d.angle=.2
sun=bpy.data.objects.new('Afternoon sun',d);studio.objects.link(sun);sun.location=(-200,-170,190);track(sun,(0,0,0))
d=bpy.data.lights.new('Soft fill','SUN');d.energy=.72;d.angle=.25
fill=bpy.data.objects.new('Soft fill',d);studio.objects.link(fill);fill.location=(160,120,190);track(fill,(0,0,0))
if site=='inubosaki':
    c=camera('Structure detail',(146,-150,101),(2,.7,ground+10),112)
    overview=camera('Headland',(460,-448,410),(-75,32,6),584)
elif site=='sunosaki':
    c=camera('Structure detail',(-121,-99,82),(0,0,ground+5),77)
    overview=camera('Headland',(-480,-420,386),(-50,-10,10),440)
elif site=='porttower':
    c=camera('Port Tower close',(-190,-260,109),(0,0,ground+67),231)
    overview=camera('Port Park from Tokyo Bay',(-440,-535,374),(29,25,ground+22),514)
    facade_camera=camera('Port Tower facade module',(-85,-108,120),(0,0,110),37)
elif site=='katakai':
    c=camera('Katakai from the Pacific',(569,-467,282),(118,-204,0),670)
    overview=camera('Kujukuri overview',(794,-805,750),(113,-158,0),1080)
elif site=='byobugaura':
    c=camera('Byobugaura cliff close',(-557,-322,195),(-272,-12,24),421)
    overview=camera('Byobugaura from Pacific Ocean',(403,-702,425),(-33,-109,12),865)
elif site=='niemonjima':
    c=camera('Niemonjima coastal rock shore',(299,-383,205),(-8,28,9),547)
    overview=camera('Niemonjima and the Futomi channel',(441,-540,372),(-146,108,9),874)
elif site=='tateyama':
    c=camera('Tateyama Sunset Pier from the bay',(-684,-460,289),(-101,135,2),765)
    overview=camera('Tateyama Bay waterfront',(-765,818,585),(-130,88,4),1000)
else:
    c=camera('Observatory close',(-105,-116,54),(1,-11,8),90)
    overview=camera('Bay cape',(-400,-445,335),(100,-20,0),520)
scene.camera=c
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=20 if site in ('katakai','byobugaura','niemonjima','tateyama') else 28
scene.render.resolution_x=1120;scene.render.resolution_y=780;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
scene.view_settings.view_transform='AgX'
if site=='katakai':
    for name,scale,strength in [('Measured coastal terrain',2.7,.27),
                                ('Chart-traced foreshore · reconstructed profile',3.1,.21),
                                ('Katakai Pacific surf water',.38,.24)]:
        mat=bpy.data.materials[name];nt=mat.node_tree
        coord=nt.nodes.new('ShaderNodeTexCoord')
        noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=3
        bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength
        bump.inputs['Distance'].default_value=.43 if name.startswith('Katakai Pacific') else .083
        nt.links.new(coord.outputs['Object'],noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],nt.nodes['Principled BSDF'].inputs['Normal'])
if site=='niemonjima':
    for name,scale,strength,distance in [
        ('Niemonjima rock ledge · outline trace',1.75,.30,.115),
        ('Four selected offshore rocky shelves · map trace',1.95,.24,.095),
        ('Pacific surface · shore distance color',.83,.18,.11),
        ('Measured coastal terrain',2.8,.26,.12),
    ]:
        material=bpy.data.materials[name]
        nt=material.node_tree
        coord=nt.nodes.new('ShaderNodeTexCoord')
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=3
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=strength
        bump.inputs['Distance'].default_value=distance
        nt.links.new(coord.outputs['Object'],noise.inputs['Vector'])
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],nt.nodes['Principled BSDF'].inputs['Normal'])
bpy.context.preferences.filepaths.save_version=0
# Avoid embedding machine-local filenames in stills we ship to the public web.
scene.render.use_stamp_filename=False
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/coast'/f'{site}.blend'),compress=True)
for o in list(terrain.objects)+list(towers.objects):o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/coast'/f'{site}.glb'),export_format='GLB',use_selection=True,export_extras=True)
close,far={'katakai':('surf','overview'),
           'byobugaura':('strata','overview'),
           'niemonjima':('island','overview'), 'tateyama':('pier','overview')}.get(site,('tower','headland'))
views=[(c,close),(overview,far)]
if site=='porttower': views.append((facade_camera,'facade-detail'))
for cam,suffix in views:
    scene.camera=cam;scene.render.filepath=str(ROOT/'docs/renders'/f'{site}-{suffix}.jpg')
    bpy.ops.render.render(write_still=True)
