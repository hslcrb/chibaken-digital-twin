import type {Object3D} from 'three';

// A glTF node with multiple material primitives loads as a Group, not a Mesh.
export function findMeasuredTerrain(root: Object3D): Object3D | undefined {
  return root.children.find(item=>typeof item.userData.sample_count==='number' && item.userData.sample_count>100);
}
