import { Vector3 } from 'three';
import type { Box3, OrthographicCamera } from 'three';

const forward=new Vector3();
const margin=1; // atlas units (km); keeps the clip planes clear of model edges

// An orthographic dolly along the viewing axis changes depth, never framing.
// Leave OrbitControls' pose untouched so the user's zoom, pivot and gestures are stable.
export function fitOverviewDepth(source:OrthographicCamera, render:OrthographicCamera, bounds:Box3) {
  if(bounds.isEmpty())return source;
  source.getWorldDirection(forward);
  let nearest=0,farthest=0;
  for(const axis of ['x','y','z'] as const){
    const dir=forward[axis],a=(bounds.min[axis]-source.position[axis])*dir,b=(bounds.max[axis]-source.position[axis])*dir;
    nearest+=Math.min(a,b);farthest+=Math.max(a,b);
  }
  const retreat=Math.max(0,source.near+margin-nearest);
  const far=Math.max(source.far+retreat,farthest+retreat+margin);
  if(!retreat&&far===source.far)return source;
  render.copy(source,false);
  render.position.addScaledVector(forward,-retreat);
  render.far=far;
  render.updateProjectionMatrix();
  render.updateMatrixWorld();
  return render;
}
