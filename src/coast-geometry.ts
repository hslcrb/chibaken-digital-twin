import type {Mesh, MeshStandardMaterial, Object3D} from 'three';

// A glTF node with multiple material primitives loads as a Group, not a Mesh.
export function findMeasuredTerrain(root: Object3D): Object3D | undefined {
  return root.children.find(item=>typeof item.userData.sample_count==='number' && item.userData.sample_count>100);
}

/** Blender's bump fallback exported the albedo as a tangent-space normal map. */
export function repairStrataNormals(terrain: Object3D): number {
  if (terrain.userData.landmark !== 'byobugaura' || !terrain.userData.stratified_face_count) return 0;
  let repaired = 0;
  terrain.traverse(item => {
    const mesh = item as Mesh;
    if (!mesh.isMesh) return;
    const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    for (const candidate of materials) {
      const material = candidate as MeshStandardMaterial;
      if (material.isMeshStandardMaterial && material.map && material.normalMap
        && material.name === 'Byobugaura · illustrated coastal strata'
        && material.normalMap.image === material.map.image) {
        // The same RGB colors may shade the rock, but their tangent-space directions are invalid.
        // Retain real surface normals and leave an independently authored future normal map alone.
        material.normalMap = null;
        material.needsUpdate = true;
        repaired++;
      }
    }
  });
  return repaired;
}
