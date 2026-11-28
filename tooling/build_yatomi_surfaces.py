"""Opt-in Yatomi Blender surface patch, attached to the OSM exporter."""

import bpy


def apply_patch_detail(data, ground, dem, make_mesh, material):
    if 'surfaces' not in data:
        return
    for face in ground.data.polygons:
        face.use_smooth = True
    # Color is an elevation palette, not impervious/vegetation classification.
    terrain_material=ground.data.materials[0]
    terrain_material.diffuse_color=(.245,.38,.19,1)
    nt=terrain_material.node_tree
    bsdf=nt.nodes.get('Principled BSDF')
    palette=nt.nodes.new('ShaderNodeVertexColor')
    palette.layer_name='ElevationPalette'
    nt.links.new(palette.outputs['Color'],bsdf.inputs['Base Color'])
    color=ground.data.color_attributes.new(name='ElevationPalette',type='BYTE_COLOR',domain='POINT')
    low,high=data.get('terrainPaletteRange',(min(map(min,data['terrain'])),max(map(max,data['terrain']))))
    for i, v in enumerate(ground.data.vertices):
        t=min(1.,max(0.,(v.co.z-low)/max(1.,high-low)))
        # pale alluvial floors → green slopes → lighter ridges (schematic).
        if t<.5:
            a,b,w=(.38,.43,.28),(.19,.34,.16),2*t
        else:
            a,b,w=(.19,.34,.16),(.47,.49,.24),2*t-1
        color.data[i].color=(*(i+w*(j-i) for i,j in zip(a,b,strict=True)),1.)
    for key,name,tint,bias in (
        ('road','OSM mapped ground roads',(.15,.14,.12),.075),
        ('waterway','OSM mapped river channels',(.09,.25,.28),.035),
    ):
        verts,faces,points=[],[],{}
        for tri in data['surfaces'][key]:
            ix=[]
            for x,y in tri:
                if (x,y) not in points:
                    points[x,y]=len(verts)
                    verts.append((x,y,dem(x,y)+bias))
                ix.append(points[x,y])
            if len(set(ix))==3: faces.append(ix)
        if faces:
            obj=make_mesh(name,verts,faces,[material(name,tint)])
            obj['mapped_faces']=len(faces)
            obj['ground_bias_m']=bias
            obj['not_measured_width']=True
