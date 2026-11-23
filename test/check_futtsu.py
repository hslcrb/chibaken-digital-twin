"""Run with Blender to check all 36 actual slab vertex groups."""
from math import isclose
import bpy
obj=bpy.data.objects.get('Exposed concrete decks')
assert obj is not None and obj['deck_count']==36
verts=[v.co for v in obj.data.vertices]
assert len(verts)==36*8,len(verts)
for i in range(36):
    a,b,c=verts[i*8:i*8+3]
    assert isclose((b-a).length,7.,abs_tol=1e-4)
    assert isclose((c-a).length,7.,abs_tol=1e-4)
    assert isclose((verts[i*8+4]-a).length,.43,abs_tol=1e-4)
assert isclose(max(v.z for v in verts),1.94+21.8,abs_tol=1e-4)
assert obj['anchor_role']=='official north support'
print('36 real deck meshes × 7m × 7m confirmed; highest floor 21.8m above the 1.94m anchor.')
