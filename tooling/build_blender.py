"""Build the .blend and export the exact Blender assets to the browser."""
import bisect, json, sys
from pathlib import Path
from mathutils import Vector
import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tooling'))
from geo import meters
from landcover_color import terrain_color
from rail_mesh import make_rail_geometry
source=json.loads((ROOT/'blender/chiba-input.json').read_text())
land_cover=json.loads((ROOT/'blender/chiba-landcover.json').read_text())['classes']
longitudes,latitudes,heights=(source[k] for k in ('longitude','latitude','land_m'))
exaggeration=source['stats']['verticalExaggeration']

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='千葉県 | Chiba Prefecture Atlas'
scene['dataset']='MLIT N03 2025-01-01 + GSI DEM10B z10'
scene['horizontal units']='kilometres; local equirectangular WGS84 center 140.3 E, 35.5 N'
scene['vertical exaggeration']=exaggeration
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1000

def group(name):
    coll=bpy.data.collections.new(name); scene.collection.children.link(coll); return coll
terrain=group('01 Terrain & ocean'); lines=group('02 Municipal outlines'); studio=group('99 Rendering only')

def xy(lon,lat):
    x,y=meters(lon,lat); return x/1000,y/1000

def z(elv): return max(0.025, elv*exaggeration/1000+0.025)
def mat(name,color,attribute=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.diffuse_color=(*color,1)
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=.91
    if attribute:
        v=m.node_tree.nodes.new('ShaderNodeVertexColor');v.layer_name='Col'
        m.node_tree.links.new(v.outputs['Color'],p.inputs['Base Color'])
    return m

def mesh(name,vertices,faces,collection,material=None):
    data=bpy.data.meshes.new(name); data.from_pydata(vertices,[],faces); data.update()
    o=bpy.data.objects.new(name,data);collection.objects.link(o)
    if material:o.data.materials.append(material)
    return o

def height(lon,lat):
    i=bisect.bisect_right(longitudes,lon)-1; j=bisect.bisect_right(latitudes,lat)-1
    i=max(0,min(i,len(longitudes)-2));j=max(0,min(j,len(latitudes)-2))
    u=(lon-longitudes[i])/(longitudes[i+1]-longitudes[i]); v=(lat-latitudes[j])/(latitudes[j+1]-latitudes[j])
    samples=[(heights[j][i],(1-u)*(1-v)),(heights[j][i+1],u*(1-v)),(heights[j+1][i],(1-u)*v),(heights[j+1][i+1],u*v)]
    total=sum(w for val,w in samples if val is not None)
    return sum(val*w for val,w in samples if val is not None)/total if total>1e-6 else 0

vertices=[]; elevation=[]; cover_codes=[]; indices={}
for j,(lat,row) in enumerate(zip(latitudes,heights)):
    for i,(lon,elv) in enumerate(zip(longitudes,row)):
        if elv is None: continue
        indices[(i,j)]=len(vertices); vertices.append((*xy(lon,lat),z(elv))); elevation.append(elv); cover_codes.append(land_cover[j][i])
faces=[]
for j in range(len(latitudes)-1):
    for i in range(len(longitudes)-1):
        corners=[indices.get((a,b)) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
        corners=[c for c in corners if c is not None]
        if len(corners)>=3:faces.append(tuple(corners))
surface=mesh('ChibaTerrain',vertices,faces,terrain,mat('Elevation tint',(1,1,1),True))
surface['source']='GSI DEM10B elevation, MLIT N03 land mask, ESA WorldCover 2021 classes'
colors=surface.data.color_attributes.new(name='Col',type='BYTE_COLOR',domain='POINT')
land_ramp=[(-5,(.29,.40,.32)),(0,(.23,.36,.28)),(10,(.19,.32,.20)),(58,(.135,.263,.155)),(135,(.175,.299,.153)),(235,(.26,.35,.164)),(380,(.37,.41,.22)),(480,(.49,.48,.32))]
for index,e in enumerate(elevation):
    for (a,c),(b,d) in zip(land_ramp,land_ramp[1:]):
        if e<=b:
            alpha=max(0,(e-a)/(b-a))
            relief=tuple(l*(1-alpha)+r*alpha for l,r in zip(c,d))
            colors.data[index].color=(*terrain_color(cover_codes[index],relief),1)
            break
    else:
        colors.data[index].color=(*terrain_color(cover_codes[index],land_ramp[-1][1]),1)
for p in surface.data.polygons:p.use_smooth=True
outline_mat=mat('Municipal boundaries',(.47,.55,.365))
cities=[]
def rings(g):return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
for item in source['municipalities']:
    lon=item['lon'];lat=item['lat']; x,y=xy(lon,lat)
    cities.append({'code':item['code'],'name':item['name'],'longitude':round(lon,6),'latitude':round(lat,6),'position':[x,z(height(lon,lat)), -y]})
    verts=[];fs=[]
    for poly in rings(item['geometry']):
        for ring in poly:
            for (l1,a1,*_),(l2,a2,*_) in zip(ring,ring[1:]):
                # Sample long boundaries at terrain grid spacing to avoid cutting through hills.
                seg=max(1,int(max(abs(l2-l1),abs(a2-a1))/.004))
                for n in range(seg):
                    p=[l1+(l2-l1)*n/seg,a1+(a2-a1)*n/seg]
                    q=[l1+(l2-l1)*(n+1)/seg,a1+(a2-a1)*(n+1)/seg]
                    xx,yy=xy(*p);xq,yq=xy(*q);d=((xq-xx)**2+(yq-yy)**2)**.5
                    if d<.001:continue
                    dx,dy=(yq-yy)/d*.019,-(xq-xx)/d*.019
                    zp=z(height(*p))+.095;zq=z(height(*q))+.095
                    k=len(verts);verts.extend([(xx+dx,yy+dy,zp),(xq+dx,yq+dy,zq),(xq-dx,yq-dy,zq),(xx-dx,yy-dy,zp)])
                    fs.append((k,k+1,k+2,k+3))
    boundary=mesh('Municipality_'+item['code'],verts,fs,lines,outline_mat)
    boundary['city_code']=item['code']; boundary['city_name']=item['name']
rail_source = json.loads((ROOT/'blender/chiba-rail.json').read_text())
rail_collection = group('03 Passenger rail · MLIT N02 2025')
rail_vertices, station_vertices = make_rail_geometry(rail_source, xy, lambda lon,lat: z(height(lon,lat)))
for name, geometry, color in [
    ('RailLines',rail_vertices,(.60,.30,.065)), ('RailStations',station_vertices,(.95,.73,.26)),
]:
    item = mesh(name,*geometry,rail_collection,mat(name,color))
    bsdf = item.active_material.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Emission Color'].default_value = (*color,1)
    bsdf.inputs['Emission Strength'].default_value = .28
    item['atlas_layer'] = 'rail'
    item['source'] = 'MLIT N02-25, CC BY 4.0 · clipped; railbed heights not recorded'
rail_collection.hide_render = True
sea=mesh('Ocean',[(-300,-300,-.08),(300,-300,-.08),(300,300,-.08),(-300,300,-.08)],[(0,1,2,3)],terrain,mat('Deep ocean',(.015,.055,.083)))
scene.world=bpy.data.worlds.new('Dusk atlas');scene.world.color=(.24,.24,.24)
def track(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def camera(name,location,target,scale):
    d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale;d.clip_end=500
    o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=location;track(o,target);return o
def sun():
    d=bpy.data.lights.new('Northwest sun','SUN');d.energy=2.3;d.angle=.11
    o=bpy.data.objects.new('Northwest sun',d);studio.objects.link(o);o.location=(-70,80,92);track(o,(0,-4,0))
sun()
cam=camera('Visitor oblique',(-108,-152,171),(-5,1,0),166)
top=camera('Coordinate audit',(0,-2,170),(0,-1,0),149)
scene.camera=cam
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=24
scene.render.resolution_x=1000;scene.render.resolution_y=1030;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=89
scene.view_settings.view_transform='AgX'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.clip_end=500
            area.spaces.active.region_3d.view_distance=160
            area.spaces.active.region_3d.view_location=(0,0,0)
            area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            area.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/chiba-prefecture.blend'),compress=True)
for o in list(terrain.objects)+list(lines.objects): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/chiba-prefecture.glb'),export_format='GLB',use_selection=True,export_extras=True)
bpy.ops.object.select_all(action='DESELECT')
for o in rail_collection.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/'public/assets/chiba-rail.glb'),export_format='GLB',use_selection=True,export_extras=True)
(ROOT/'public/data/atlas.json').write_text(json.dumps({'municipalities':cities,'stats':source['stats']},ensure_ascii=False,separators=(',',':')))
if '--render' in sys.argv:
    for c,slug in [(cam,'boso-oblique'),(top,'chiba-overhead'),(camera('South Boso',(-65,-126,54),(-9,-47,0),72),'south-boso')]:
        scene.camera=c;scene.render.filepath=str(ROOT/f'docs/renders/{slug}.jpg');bpy.ops.render.render(write_still=True)
