"""Blender-native study of the three extant Sakura Samurai residences."""
import json
import math
import os
from pathlib import Path
import random

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT/'blender/sakura/samurai-street.json').read_text())
H, S, DEM = DATA['halfM'], DATA['stepM'], DATA['dem']
N = len(DEM)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = 'Sakura Samurai street | public exterior before rethatching'
scene.unit_settings.system = 'METRIC'
geo = bpy.data.collections.new('01 · Exportable meshes')
scene.collection.children.link(geo)
rig = bpy.data.collections.new('02 · Cycles lighting and cameras')
scene.collection.children.link(rig)

def material(name, color, roughness=.82, metallic=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=roughness
    p.inputs['Metallic'].default_value=metallic
    return m

def surface_tooth(m, grain, strength, distance, stretch=(1,1,1)):
    # Fine procedural roughness is used for the Cycles source, not baked
    # into a misleading photographic texture or embedded in the web asset.
    node=m.node_tree.nodes; link=m.node_tree.links.new
    coord=node.new('ShaderNodeTexCoord')
    scale=node.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=stretch
    link(coord.outputs['Object'],scale.inputs[0])
    noise=node.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=grain
    noise.inputs['Detail'].default_value=3.7;link(scale.outputs['Vector'],noise.inputs['Vector'])
    bump=node.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=distance
    link(noise.outputs['Fac'],bump.inputs['Height']);link(bump.outputs['Normal'],node['Principled BSDF'].inputs['Normal'])

def mesh(name, vertices, faces, mat, colors=None, smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vertices,[],faces);data.update()
    data.materials.append(mat)
    o=bpy.data.objects.new(name,data);geo.objects.link(o)
    if smooth:
        for p in data.polygons:p.use_smooth=True
    if colors is not None:
        col=data.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        for a,c in zip(col.data,colors,strict=True):a.color=(*c,1)
        nodes=mat.node_tree.nodes
        n=nodes.new('ShaderNodeVertexColor');n.layer_name=col.name
        mat.node_tree.links.new(n.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    return o

def height(e,n):
    u=max(0,min(N-1,(e+H)/S));v=max(0,min(N-1,(n+H)/S))
    i,j=min(N-2,int(u)),min(N-2,int(v));u-=i;v-=j
    a,b,c,d=DEM[j][i],DEM[j][i+1],DEM[j+1][i],DEM[j+1][i+1]
    return a+(b-a)*u+(d-b)*v if u>=v else a+(d-c)*u+(c-a)*v

def segments(ring):return zip(ring,ring[1:]+ring[:1])

def rim_distance(x,y,ring):
    t=Vector((x,y));result=float('inf')
    for v,w in segments(ring):
        v,w=Vector(v),Vector(w);d=w-v
        u=max(0,min(1,(t-v).dot(d)/d.length_squared))
        result=min(result,(v+u*d-t).length)
    return result

def band(g,a,b,left,right,z0,z1,offset=0):
    tangent=(b-a).normalized();out=Vector((tangent.y,-tangent.x))
    p=a+tangent*left+out*offset;q=a+tangent*right+out*offset
    v,f=g;i=len(v);v.extend([(*p,z0),(*q,z0),(*q,z1),(*p,z1)])
    f.append((i,i+1,i+2,i+3))

def prism(g,x0,x1,y0,y1,z0,z1):
    v,f=g;i=len(v);v.extend((x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)))
    f.extend(tuple(i+j for j in t) for t in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))

def ribbon(g,points,width,raise_m):
    v,f=g
    aligned=[]
    for a,b in zip(points,points[1:]):
        a,b=Vector(a),Vector(b)
        k=max(1,math.ceil((b-a).length/.7))
        aligned.extend(a.lerp(b,i/k) for i in range(k))
    aligned.append(Vector(points[-1]))
    start=len(v)
    for i,c in enumerate(aligned):
        a=(c-aligned[max(0,i-1)]).normalized() if i else (aligned[1]-c).normalized()
        b=(aligned[i+1]-c).normalized() if i+1<len(aligned) else a
        t=Vector((a.y+b.y,-a.x-b.x))
        if t.length_squared<.1:t=Vector((a.y,-a.x))
        t.normalize();t*=width/ max(.68,t.dot(Vector((a.y,-a.x))))
        v.extend((*p,height(*p)+raise_m) for p in (c-t,c+t))
        if i:
            k=start+i*2;f.append((k-2,k-1,k+1,k))

def ground_color(x,y,z):
    wav=.011*math.sin(x*.71+y*.5)+.014*math.sin(x*.067-y*.137)
    warm=max(0,1-abs(y+51+(x-40)*.045)/22)*max(0,min(1,(x+5)/10,(91-x)/12))
    return (.168+.086*warm+wav,.225+.016*warm+wav,.11+.015*warm+wav)

v=[(i*S-H,j*S-H,z) for j,r in enumerate(DEM) for i,z in enumerate(r)]
f=[]
for j in range(N-1):
    for i in range(N-1):
        k=j*N+i;f.extend(((k,k+1,k+N+1),(k,k+N+1,k+N)))
ground_mat=material('Late-autumn ground',(.18,.23,.11))
surface_tooth(ground_mat,8,.27,.085)
ground=mesh('GSI_samurai_ground',v,f,ground_mat,[ground_color(*p) for p in v],True)
ground['dem_points']=N*N
ground['spacing_m']=S
asphalt=([],[])
for rank,points in DATA['roads']:ribbon(asphalt,points,{0:.86,1:1.66,2:2.6}.get(rank,3.1),.11)
mesh('GSI_samurai_road_centerline',*asphalt,material('Faded grey lane asphalt',(.157,.154,.143),.94))

wood=material('Aged cryptomeria / exterior timber',(.135,.080,.043))
slat=material('Lightly weathered timber grain',(.225,.151,.085))
surface_tooth(wood,15,.30,.043,(2.9,2.9,.12))
surface_tooth(slat,14,.28,.040,(2.9,2.9,.12))
dark=material('Closed dark wooden screens',(.060,.049,.038))
stone=material('Foundation and worn stone paving',(.305,.294,.25))
plaster={
    'Takei':material('Takei / aged ochre plaster',(.54,.426,.252)),
    'Tajima':material('Tajima / cream plaster',(.72,.633,.44)),
    'Kawahara':material('Kawahara / white plaster',(.736,.711,.633)),
}
for h in DATA['houses']:
    name=h['id'];ring=h['ring'];wall=h['wall'];x,y=h['centroid']
    base=max(height(*p) for p in wall)+.09
    eave=base+h['eaveM']; rise=h['riseM']
    limit=max(rim_distance(sum(q[0] for q in t)/3,sum(q[1] for q in t)/3,ring) for t in h['roof'])
    def top(x,y):
        t=min(1,rim_distance(x,y,ring)/limit)
        # A broad shoulder and a small rounded peak for thatch; a flatter
        # shoulder and less height for the smaller dark Takei silhouette.
        return eave+rise*(1-(1-t)**(1.24 if name!='Takei' else 1.07))
    roof_xyz=[];roof_faces=[];point_index={};pigment=[]
    colors={'Takei':(.132,.146,.158),'Tajima':(.225,.171,.106),'Kawahara':(.166,.134,.088)}[name]
    def idx(p):
        k=tuple(p)
        if k not in point_index:
            a,b=k;z=top(a,b)
            wav=.014*math.sin(a*13.8+b*8.3)+.010*math.cos(b*21.9)-.011*math.sin(a*1.35+b*.83)
            if name=='Takei':wav*=.45
            point_index[k]=len(roof_xyz)
            roof_xyz.append((a,b,z+wav*.10))
            pigment.append(tuple(max(.035,c+wav) for c in colors))
        return point_index[k]
    for t in h['roof']:roof_faces.append(tuple(idx(p) for p in t))
    mat=material(name+' / '+('dark roof' if name=='Takei' else 'thatch'),colors,.44 if name=='Takei' else .92,.20 if name=='Takei' else 0)
    surface_tooth(mat,30 if name=='Takei' else 18,.23 if name=='Takei' else .34,
                  .032 if name=='Takei' else .067,(1.0,3.0 if name=='Takei' else 1.2,.52))
    o=mesh(name+('_hip_roof' if name=='Takei' else '_thatch'),roof_xyz,roof_faces,mat,pigment,True)
    o['recorded_floor_m2']=h['officialFloorAreaM2'];o['mapped_outline_m2']=h['areaM2']
    panels=([],[]);frame=([],[]);plinth=([],[]);screens=([],[]);boards=([],[])
    # Use each actual mapped segment; inset walls are synthetic and interiors closed.
    for a,b in segments(ring):
        a,b=Vector(a),Vector(b);L=(b-a).length
        band(frame,a,b,0,L,eave-(.13 if name=='Takei' else .27),eave,.005)
    for a,b in segments(wall):
        a,b=Vector(a),Vector(b);L=(b-a).length
        if L<.05:continue
        band(plinth,a,b,0,L,min(height(*a),height(*b))-.24,base+.16,.018)
        band(panels,a,b,0,L,base+.16,eave+.13)
        front=(b-a).normalized().x>.3
        band(boards,a,b,0,L,base+.17,base+(.84 if name=='Takei' else .72),.043)
        for j in range(1,max(2,int(L/.23))):
            d=L*j/max(2,int(L/.23))
            band(frame,a,b,d-.014,d+.014,base+.2,base+.73,.053)
        if front and L>3.1:
            door=(.40 if name=='Takei' else .42)*L
            dw=min(1.12,L*.22)
            band(screens,a,b,door-dw,door+dw,base+.18,base+1.93,.056)
            for j in range(1,9):
                p=door-dw+j*dw/4.5
                band(boards,a,b,p-.017,p+.017,base+.24,base+1.90,.072)
            band(frame,a,b,door-dw-.12,door+dw+.12,base+1.91,base+2.03,.081)
        for j in range(max(1,math.ceil(L/2.2))+1):
            d=L*j/max(1,math.ceil(L/2.2))
            band(frame,a,b,max(0,d-.058),min(L,d+.058),base+.16,eave,.084)
        band(frame,a,b,0,L,base+1.98,base+2.075,.045)
    for tri in h['floor']:
        v,f=plinth;i=len(v);v.extend((px,py,base+.16) for px,py in tri);f.append((i,i+1,i+2))
    mesh(name+'_masonry_plinth',*plinth,stone)
    mesh(name+'_plaster_panels',*panels,plaster[name])
    mesh(name+'_structural_timbers',*frame,wood)
    mesh(name+'_weathered_panelling',*boards,slat)
    mesh(name+'_dark_screens',*screens,dark)

banks=([],[]);gates=([],[]);gate_boards=([],[]);paving=([],[])
for a,b in DATA['banks']:
    a,b=Vector(a),Vector(b)
    for j in range(10):
        p=a.lerp(b,j/10);q=a.lerp(b,(j+1)/10)
        v,f=banks;k=len(v)
        for c in (p,q):
            for off,dz in ((-.74,-.065),(-.27,.46),(.40,.62),(1.15,-.065)):
                nn=c.y+off;v.append((c.x,nn,height(c.x,nn)+dz))
        f.extend((k+j,k+j+4,k+j+5,k+j+1) for j in range(3))
banks_mat=material('Clipped hedge earthen banks',(.229,.283,.119))
mesh('Street_earthen_banks',*banks,banks_mat,smooth=True)
for h in DATA['houses']:
    x,y=h['gateEastM'],h['gateNorthM'];base=height(x,y)-.025
    for u in (-1.27,1.27):prism(gates,x+u-.105,x+u+.105,y-.13,y+.14,base,base+2.26)
    prism(gates,x-1.56,x+1.54,y-.23,y+.22,base+1.98,base+2.19)
    v,f=gates;i=len(v);v.extend([(x-1.7,y-.72,base+2.18),(x+1.7,y-.72,base+2.18),
                                (x+1.7,y+.67,base+2.48),(x-1.7,y+.67,base+2.48)])
    f.append((i,i+1,i+2,i+3))
    for j in range(17):
        u=x-1.15+j*.137
        if j==8:continue
        prism(gate_boards,u,u+.126,y-.095,y+.026,base+.06,base+1.96)
    ys=min(p[1] for p in h['ring'])-1.25
    endpoint=Vector((h['centroid'][0],ys))
    entrance=Vector((x,y+1.0))
    for i in range(1,max(2,int((endpoint-entrance).length/.62))):
        t=i/max(2,int((endpoint-entrance).length/.62))
        p=entrance.lerp(endpoint,t);z=height(*p)
        prism(paving,p.x-.33,p.x+.33,p.y-.23,p.y+.23,z-.08,z+.115)
    ribbon(paving,[(x,y-1.6),(x,y+1.2)],.52,.118)
mesh('Street_public_gate_frames',*gates,wood)
mesh('Street_public_gate_boards',*gate_boards,slat)
mesh('Street_worn_paving',*paving,stone)

def foliage(kind):
    rng=random.Random(220+kind)
    v=[];f=[];colors=[]
    palette=(.134,.249,.064) if kind==0 else (.103,.215,.066)
    if kind:
        for j,(xx,yy,thick) in enumerate(((0,0,.20),(-.72,-.28,.09),(.63,.52,.10))):
            v0=len(v)
            for z,cx,cy,rad in ((0,0,0,thick),(4.8+1.9*(j==0),xx,yy,thick*.33)):
                v.extend((cx+rad*math.cos(a*math.tau/6),cy+rad*math.sin(a*math.tau/6),z) for a in range(6))
            f.extend((v0+i,v0+(i+1)%6,v0+(i+1)%6+6,v0+i+6) for i in range(6))
            colors.extend([(.17,.112,.071)]*12)
    for k in range(9 if kind else 4):
        a=k*2.39996;d=rng.uniform(.30,2.6) if kind else .28
        x,y=d*math.cos(a),d*math.sin(a);z=rng.uniform(4.2,7.8) if kind else rng.uniform(.35,.68)
        width=rng.uniform(1.15,2.55) if kind else rng.uniform(.33,.61)
        tall=width*(.72 if kind else .84)
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
        bm.verts.index_update();start=len(v)
        for p in bm.verts:
            px,py,pz=p.co;r=rng.uniform(.84,1.18)
            v.append((x+px*r*width,y+py*r*width,z+pz*r*tall))
            shade=rng.uniform(.75,1.24)*(1+.23*pz)
            colors.append(tuple(m*shade for m in palette))
        f.extend(tuple(start+i.index for i in face.verts) for face in bm.faces)
        bm.free()
    o=mesh('Public grounds '+('canopy' if kind else 'hedge')+' prototype',v,f,material('Foliage '+str(kind),palette),colors,True)
    data=o.data;bpy.data.objects.remove(o,do_unlink=True)
    return data

prototypes=[foliage(k) for k in range(2)]
parent=bpy.data.objects.new('Public grounds / shared vegetation meshes',None)
geo.objects.link(parent)
for x,y,k,scale,angle in DATA['hedges']:
    o=bpy.data.objects.new('Canopy' if k else 'Roadside hedge',prototypes[k]);geo.objects.link(o);o.parent=parent
    o.location=(x,y,height(x,y)+(.47 if not k else -.10));o.rotation_euler.z=angle;o.scale=(scale,)*3

for o in geo.objects:o.select_set(True)
bpy.context.view_layer.objects.active=ground
out=Path(os.environ.get('CHIBA_SAMURAI_OUTPUT',str(ROOT/'public/assets/sakura')))
out.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out/'samurai-street.glb'),export_format='GLB',use_selection=True,
 export_yup=True,export_extras=True,export_gpu_instances=os.environ.get('CHIBA_SAMURAI_INSTANCING','1')!='0')
if os.environ.get('CHIBA_SAMURAI_EXPORT_ONLY')=='1':raise SystemExit(0)

scene['source']='GSI DEM5A + GSI vector + Sakura City public exterior worksheet. No photos embedded.'
scene['snapshot']='2026-11-28 before Tajima roof works. Public exteriors only; roof elevations and gate positions illustrative.'
world=bpy.data.worlds.new('Late autumn open air')
scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.50,.66,.83,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.53
sun=bpy.data.objects.new('Low afternoon sun',bpy.data.lights.new('Low afternoon sun','SUN'))
rig.objects.link(sun);sun.rotation_euler=(.70,-.52,-.50);sun.data.energy=2.45;sun.data.angle=.098
scene.render.engine='CYCLES';scene.cycles.samples=36;scene.cycles.use_denoising=False
scene.render.resolution_x=1440;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=91
bpy.context.preferences.filepaths.save_version=0
for i,(name,eye,target,width) in enumerate([
    ('sakura-samurai-street',(32,-113,66),(39,-61,31),88),
    ('sakura-samurai-gate',(23,-79,31.2),(31,-62,30.75),0),
]):
    camera=bpy.data.objects.new(name,bpy.data.cameras.new(name))
    rig.objects.link(camera);camera.location=eye
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO' if width else 'PERSP'
    if width:camera.data.ortho_scale=width
    else:camera.data.lens=44
    if not i:scene.camera=camera
scene.render.filepath='//../../docs/renders/sakura-samurai-street.jpg'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/sakura/samurai-street.blend'),compress=True)
for camera in rig.objects:
    if camera.type!='CAMERA':continue
    scene.camera=camera
    scene.render.filepath=str(ROOT/'docs/renders'/f'{camera.name}.jpg')
    bpy.ops.render.render(write_still=True)
