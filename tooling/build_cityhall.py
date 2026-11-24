"""Enrich the surveyed sides and the design-derived northeast high wing of the existing Chiba CityGML Blender scene."""
import math, sys
from collections import defaultdict
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tooling'))
from cityhall_facade import clip_to_triangle, selected_side, northeast_glass

scene=bpy.context.scene
wall=bpy.data.objects['PLATEAU_LoD2_wall']
polys=wall.data.polygons
vertices=wall.data.vertices
by_vertex=defaultdict(list)
for f in polys:
    for v in f.vertices: by_vertex[v].append(f.index)
# The official point (140°06′24″ E, 35°36′27″ N) is inside the site,
# not the wall; match the linked high/low wings in the exported mesh itself.
origin=next(f.index for f in polys if -76.80<min(vertices[i].co.x for i in f.vertices)<-76.77
            and -605.11<f.center.y<-562 and 1200<f.area<1500 and f.normal.x<-.76)
indices={origin};chain=[origin]
for i in chain:
    for v in polys[i].vertices:
        for k in by_vertex[v]:
            if k not in indices:
                indices.add(k);chain.append(k)
if len(chain)!=193: raise ValueError('Unexpected City Hall PLATEAU wall topology')
roles={'Glass':((.10,.204,.24),.21,.27),'White fascia':((.72,.73,.72),.56,.04),
       'Warm louvre':((.53,.32,.19),.62,.02),'Dark mullion':((.13,.15,.16),.47,.25)}
parts=defaultdict(lambda:[[],[]])
source_walls=defaultdict(int)
for idx in chain:
    f=polys[idx];side=selected_side(f.normal)
    if not side: continue
    source_walls[side]+=1
    normal=Vector((f.normal.x,f.normal.y,0)).normalized()
    tangent=Vector((normal.y,-normal.x,0))
    points=[vertices[i].co for i in f.vertices]
    projected=[(p.dot(tangent),p.z) for p in points]
    low,high=min(p[0] for p in projected),max(p[0] for p in projected)
    base,top=min(p[1] for p in projected),max(p[1] for p in projected)
    if high-low<2.1 or top-base<.4:continue
    n_dist=sum(p.dot(normal) for p in points)/len(points)
    low_wing=sum(p.x for p in points)/len(points)>-9 and top<36.0
    def patch(role,rect,depth,thickness=0):
        clipped=clip_to_triangle(projected,rect)
        if len(clipped)<3:return
        area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(clipped,clipped[1:]+clipped[:1])))*.5
        if area<.015:return
        mesh,faces=parts[(side,role)]
        off=len(mesh); count=len(clipped)
        for step in [depth]+([depth-thickness] if thickness else []):
            for u,z in clipped:mesh.append(tuple(tangent*u+normal*(n_dist+step)+Vector((0,0,z))))
        front=tuple(range(off,off+count))
        if (Vector(mesh[front[1]])-Vector(mesh[front[0]])).cross(Vector(mesh[front[2]])-Vector(mesh[front[0]])).dot(normal)<0:front=tuple(reversed(front))
        faces.append(front)
        if thickness:
            for a,b in zip(front,front[1:]+front[:1]):faces.append((b,a,a+count,b+count))
    if side=='northeast':
        for left,right,bottom,top in northeast_glass(n_dist):
            patch('Glass',(left,right,bottom,top),.076)
            for column in range(math.floor(left/1.8)+1,math.ceil(right/1.8)):
                x=column*1.8
                patch('Dark mullion',(x-.021,x+.021,bottom,top),.105)
        continue
    for flevel in range(12):
        # Floor rhythm inferred from photo and gross geometry, not a shop drawing.
        height=3.06+flevel*(4.36 if low_wing else 4.18)
        if height>top or height+4.36<base:continue
        patch('White fascia',(low,high,height,height+.7),.13,.12)
        patch('Glass',(low,high,height+.75,height+3.89),.076)
        for col in range(math.floor(low/2.4),math.ceil(high/2.4)):
            x=col*2.4
            patch('Dark mullion',(x-.026,x+.026,height+.75,height+3.87),.112,.043)
        if low_wing:
            for lift in (1.12,1.48,1.84,2.20):
                patch('Warm louvre',(low,high,height+lift,height+lift+.095),.26,.10)
        else:
            patch('White fascia',(low,high,height+3.77,height+3.97),.22,.13)

name='Chiba City Hall · survey-aligned facade addition'
old=bpy.data.collections.get(name)
if old:
    for ob in list(old.objects):bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.collections.remove(old)
collection=bpy.data.collections.new(name);scene.collection.children.link(collection)
for (side,role),(verts,faces) in parts.items():
    mesh=bpy.data.meshes.new(f'{side} {role}');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(f'City Hall {side} {role}',mesh);collection.objects.link(ob)
    m=bpy.data.materials.get('City Hall '+role)
    if m is None:
        color,rough,metal=roles[role];m=bpy.data.materials.new('City Hall '+role);m.use_nodes=True;m.diffuse_color=(*color,1)
        node=m.node_tree.nodes.get('Principled BSDF')
        for key,value in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal)]:node.inputs[key].default_value=value
    mesh.materials.append(m)
    ob['photo_inferred']=side!='northeast'
    ob['base_source']='Chiba City PLATEAU CityGML 2024'
    if side=='northeast':
        ob['design_document']='Chiba City, 2018 basic design sheet A-19; proposal, not an as-built glazing schedule'
    else:
        ob['verified_sides']='southwest, southeast; image appearance, not exact glass schedule'
    ob['source_wall_faces']=source_walls[side]
    print('CITYHALL',side,role,len(verts),len(faces),source_walls[side])
scene['cityhall facade references']='2023 Chiba Dayori, 2024 municipal slide, TOTO built-case; northeast high wing: 2018 sheet A-19, not as built'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender/city/chiba-centre.blend'),compress=True)
bpy.ops.object.select_all(action='DESELECT')
for o in collection.objects:o.select_set(True)
out=ROOT/'.source-cache';out.mkdir(exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(out/'chiba-cityhall-raw.glb'),export_format='GLB',use_selection=True,export_extras=True)
scene.render.resolution_x=1000;scene.render.resolution_y=690;scene.eevee.taa_render_samples=14
camera=scene.camera;camera.data.ortho_scale=202
for tag,point in [('southwest',(-205,-810,105)),('southeast',(206,-798,97)),('northeast',(230,-420,105))]:
    camera.location=point
    camera.rotation_euler=(Vector((-4,-591,25))-camera.location).to_track_quat('-Z','Y').to_euler()
    for variant in (('before','after') if tag in ('southwest','northeast') else ('after',)):
        for obj in collection.objects:
            obj.hide_render=variant=='before' and (tag=='southwest' or 'northeast' in obj.name)
        scene.render.filepath=str(ROOT/'docs/renders'/f'cityhall-{tag}-{variant}.jpg')
        bpy.ops.render.render(write_still=True)
