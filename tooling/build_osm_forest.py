"""Build portable municipal woods with Blender linked meshes + glTF GPU instancing."""
import argparse
import collections
import gzip
import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]


def material(label):
    data = bpy.data.materials.new(label)
    data.use_nodes = True
    nodes = data.node_tree.nodes
    attr = nodes.new('ShaderNodeVertexColor')
    attr.layer_name = 'ForestTone'
    bsdf = nodes['Principled BSDF']
    bsdf.inputs['Roughness'].default_value = .9
    data.node_tree.links.new(attr.outputs['Color'], bsdf.inputs['Base Color'])
    return data


def tree_mesh(kind, mat):
    rng = random.Random(620311 + kind)
    verts, faces, colors = [], [], []
    heights = (9.2, 11.8, 8.3)
    palettes = ((.081,.169,.045),(.052,.132,.067),(.141,.218,.055))
    h = heights[kind]
    leaf = palettes[kind]
    bark = (.158,.086,.043)

    def branch(p, q, base, tip, sides=5):
        p, q = Vector(p), Vector(q)
        axis = (q-p).normalized()
        u = axis.cross(Vector((0,1,0))).normalized()
        v = axis.cross(u)
        idx = len(verts)
        for anchor, radius in ((p,base),(q,tip)):
            for i in range(sides):
                angle = math.tau*i/sides
                verts.append(tuple(anchor+(u*math.cos(angle)+v*math.sin(angle))*radius))
                colors.append(bark)
        for i in range(sides):
            j = (i+1)%sides
            faces.append((idx+i,idx+j,idx+j+sides,idx+i+sides))
        faces.extend((tuple(idx+i for i in range(sides-1,-1,-1)),
                      tuple(idx+sides+i for i in range(sides))))

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
    bm.verts.index_update()
    shell = [Vector(v.co) for v in bm.verts]
    skin = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()

    def crown(p, sz):
        idx = len(verts)
        for point in shell:
            sx,sy,sz0 = (s*(.89+.22*rng.random()) for s in sz)
            verts.append((p[0]+point.x*sx, p[1]+point.y*sy, p[2]+point.z*sz0))
            shade = (.82 + .24*rng.random())*(1+.15*point.z)
            colors.append(tuple(c*shade for c in leaf))
        faces.extend(tuple(idx+k for k in f) for f in skin)

    branch((0,0,-.18),(.17,-.14,h*.59),.26,.126)
    branch((.17,-.14,h*.59),(.23,.12,h*.95),.126,.032,4)
    for idx in range(5):
        angle = idx*2.39996+rng.uniform(-.25,.25)
        if kind == 1:
            z = h*(.42+.101*idx)
            radius = 1.81-idx*.29
            reach = radius*.72
            dims = (radius,radius*.91,.83+idx*.10)
        else:
            z = h*(.61+rng.uniform(0,.23)) if idx<4 else h*.89
            reach = rng.uniform(1.25,2.10) if idx<4 else .21
            dims = (rng.uniform(1.45,2.12),rng.uniform(1.31,1.94),rng.uniform(1.2,1.72))
        x,y = reach*math.cos(angle), reach*math.sin(angle)
        branch((.11,-.11,z*.83),(x*.83,y*.83,z),.091,.035,4)
        crown((x,y,z),dims)
    mesh = bpy.data.meshes.new(('Broad canopy','Needle profile','Mixed grove')[kind])
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    attr = mesh.color_attributes.new(name='ForestTone',type='BYTE_COLOR',domain='POINT')
    for i,c in enumerate(colors):
        attr.data[i].color = (*c,1)
    mesh.color_attributes.active_color = attr
    mesh.color_attributes.render_color_index = 0
    for face in mesh.polygons:
        face.use_smooth = True
    return mesh


def studio(scene, context_blend, out, location, prefix):
    if context_blend:
        with bpy.data.libraries.load(str(context_blend),link=False) as (src,dst):
            if 'Atlas mesh export' not in src.collections:
                raise ValueError('No municipal city context collection in .blend')
            dst.collections = ['Atlas mesh export']
        scene.collection.children.link(dst.collections[0])
    scene.world = bpy.data.worlds.new('Spring cloudless sky')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (.35,.49,.67,1)
    bg.inputs['Strength'].default_value = .55
    sun = bpy.data.lights.new('Warm angled sun', 'SUN')
    sun.energy, sun.angle = 2.4, .045
    key = bpy.data.objects.new('Sun',sun)
    scene.collection.objects.link(key)
    key.rotation_euler = (.60,-.73,-.55)
    camera = bpy.data.cameras.new('Forest survey oblique')
    camera.type = 'ORTHO'; camera.clip_end = 10000
    ob = bpy.data.objects.new('Forest survey oblique',camera)
    scene.collection.objects.link(ob)
    scene.camera = ob
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 91
    x,y = location
    for name,diameter,dx,dy,dz in (
        (prefix+'-oblique',2050,-1250,-1600,1200),
        (prefix+'-close',490,-430,-515,264),
    ):
        point = Vector((x,y,27))
        ob.location = point + Vector((dx,dy,dz))
        ob.rotation_euler = (point-ob.location).to_track_quat('-Z','Y').to_euler()
        camera.ortho_scale = diameter
        scene.render.filepath = str(out/name)+'.jpg'
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name',default='Sakura')
    parser.add_argument('--render-prefix',default='sakura-forest')
    parser.add_argument('--instances',type=Path,default=ROOT/'public/data/osm/sakura-forest-instances.json.gz')
    parser.add_argument('--output',type=Path,default=ROOT/'public/assets/osm/sakura-forest.glb')
    parser.add_argument('--ground-output',type=Path,default=ROOT/'public/assets/osm/sakura-forest-ground.glb')
    parser.add_argument('--blend',type=Path,default=ROOT/'blender/osm/sakura-forest.blend')
    parser.add_argument('--render-dir',type=Path)
    parser.add_argument('--city-context',type=Path)
    parser.add_argument('--camera',type=float,nargs=2,default=(3100,-4460))
    parser.add_argument('--reference',type=Path,help='Optional mesh-reused but non-instanced GLB for baseline.')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    data = json.loads(gzip.decompress(args.instances.read_bytes()))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = args.name+' · OSM woodland representative tree meshes'
    foliage = bpy.data.collections.new(args.name+' woodland · shared prototypes per tile')
    scene.collection.children.link(foliage)
    mat = material('Spring forest tones · representative')
    prototypes = [tree_mesh(i,mat) for i in range(3)]
    roots = {}
    tree_count = collections.Counter()
    tile = data['tileM']
    for index,(x,y,z,k,scale,rotation,_) in enumerate(data['trees']):
        # An empty per spatial tile makes exported InstancedMesh bounds small
        # enough for Three.js's normal camera-frustum culling.
        ix,iy = math.floor(x/tile),math.floor(y/tile)
        loc = Vector((ix*tile,iy*tile,0))
        key = (ix,iy)
        if key not in roots:
            parent = bpy.data.objects.new(f'Woodland tile {ix:+03d} {iy:+03d}', None)
            foliage.objects.link(parent)
            parent.location = loc
            parent['forest_tile'] = True
            roots[key] = parent
        ob = bpy.data.objects.new(f'Tree {index:05d}',prototypes[k])
        foliage.objects.link(ob)
        ob.parent = roots[key]
        ob.location = Vector((x,y,z-.025))-loc
        ob.scale = (scale,scale,scale)
        ob.rotation_euler.z = rotation
        tree_count[k] += 1

    # Display actual woodland extent at wide zoom, not artificial shadows
    # between sparse representative specimens. The source clips every face to
    # one GSI triangle; a slight constant lift avoids a depth tie.
    floor = bpy.data.materials.new('Mapped woodland understory · muted green')
    floor.diffuse_color=(.133,.218,.081,1)
    floor.use_nodes=True
    floor.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=floor.diffuse_color
    for ix,iy,triangles in data['understory']:
        vertices=[]
        faces=[]
        unique={}
        for triangle in triangles:
            face=[]
            for x,y,z in triangle:
                p=(x-ix*tile,y-iy*tile,z+.12)
                if p not in unique:
                    unique[p]=len(vertices)
                    vertices.append(p)
                face.append(unique[p])
            v,w,t=[Vector(vertices[k]) for k in face]
            if (w-v).cross(t-v).z<0:
                face.reverse()
            faces.append(face)
        cover=bpy.data.meshes.new(f'Understory cover {ix:+03d} {iy:+03d}')
        cover.from_pydata(vertices,[],faces);cover.update()
        cover.materials.append(floor)
        ob=bpy.data.objects.new(cover.name,cover)
        ob.location=(ix*tile,iy*tile,0)
        ob['forest_ground']=True
        foliage.objects.link(ob)
    for path in (args.blend,args.output,args.ground_output):
        path.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(args.blend),compress=True)
    for obj in foliage.objects:
        obj.select_set(not obj.get('forest_ground',False))
    def export(path,instanced):
        bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',
                use_selection=True, export_gpu_instances=instanced,
                export_extras=True, export_materials='EXPORT')
    export(args.output,True)
    if args.reference:
        export(args.reference,False)
    for obj in foliage.objects:
        obj.select_set(obj.get('forest_ground',False))
    export(args.ground_output,False)
    print('trees',sum(tree_count.values()),dict(tree_count),'tiles',len(roots),flush=True)
    if args.render_dir:
        args.render_dir.mkdir(parents=True,exist_ok=True)
        studio(scene,args.city_context,args.render_dir,args.camera,args.render_prefix)


if __name__ == '__main__':
    main()
