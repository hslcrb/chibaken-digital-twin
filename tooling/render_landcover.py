"""Render the current WorldCover and surface-water models together."""
import sys
from pathlib import Path

import bpy

out = Path(sys.argv[sys.argv.index('--') + 1])
scene = bpy.context.scene
scene.camera = bpy.data.objects['Coordinate audit']
scene.render.filepath = str(out)
scene.render.resolution_x = 1000
scene.render.resolution_y = 1030
scene.eevee.taa_render_samples = 24
bpy.ops.render.render(write_still=True)
