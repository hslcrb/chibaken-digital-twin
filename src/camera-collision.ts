import {Box3,Mesh,Ray,Triangle,Vector3} from 'three';
import type {Object3D} from 'three';

type SolidSurface={triangle:Triangle;normal:Vector3;bounds:Box3};
export class TriangleGrid {
 private cells=new Map<string,SolidSurface[]>();
 private large:SolidSurface[]=[];
 private cellSize:number; private accepted:(point:Vector3)=>boolean;
 constructor(cellSize:number,accepted:(point:Vector3)=>boolean=()=>true){this.cellSize=cellSize;this.accepted=accepted;}
 private index(v:number){return Math.floor(v/this.cellSize);}
 add(triangle:Triangle){
  const {a,b,c}=triangle;
  const minX=this.index(Math.min(a.x,b.x,c.x)),maxX=this.index(Math.max(a.x,b.x,c.x));
  const minZ=this.index(Math.min(a.z,b.z,c.z)),maxZ=this.index(Math.max(a.z,b.z,c.z));
  const normal=triangle.getNormal(new Vector3());
  if(!normal.lengthSq())return;
  const surface={triangle,normal,bounds:new Box3().setFromPoints([a,b,c])};
  if((maxX-minX+1)*(maxZ-minZ+1)>36){this.large.push(surface);return;}
  for(let x=minX;x<=maxX;x++)for(let z=minZ;z<=maxZ;z++){
   const key=x+':'+z,list=this.cells.get(key);
   if(list)list.push(surface);else this.cells.set(key,[surface]);
  }
 }
 segment(ray:Ray,distance:number,radius:number){
  const x=ray.origin.x,z=ray.origin.z,dx=x+ray.direction.x*distance,dz=z+ray.direction.z*distance;
  const minX=this.index(Math.min(x,dx)-radius),maxX=this.index(Math.max(x,dx)+radius);
  const minZ=this.index(Math.min(z,dz)-radius),maxZ=this.index(Math.max(z,dz)+radius);
  const candidates=new Set<SolidSurface>();
  if((maxX-minX+1)*(maxZ-minZ+1)>3000)return;
  for(let a=minX;a<=maxX;a++)for(let b=minZ;b<=maxZ;b++)for(const hit of this.cells.get(a+':'+b)??[])candidates.add(hit);
  for(const hit of this.large)candidates.add(hit);
  const offsetRay=ray.clone(),intersection=new Vector3(),nearest=new Vector3(),center=new Vector3();
  const along=new Vector3(),start=new Vector3(),av=new Vector3(),ad=new Vector3(),edgeNormal=new Vector3();
  const segmentBounds=new Box3().setFromPoints([ray.origin,ray.at(distance,center)]).expandByScalar(radius);
  let first=distance+1,barrier:Vector3|undefined;
  const checkHit=(travel:number,point:Vector3,nextNormal:Vector3)=>{
   if(travel<=distance&&travel<first&&nextNormal.dot(ray.direction)<-1e-9&&this.accepted(point)){
    first=travel;barrier=nextNormal.clone();
   }
  };
  function root(a:number,b:number,c:number){
   if(a<1e-12)return Infinity;
   const disc=b*b-a*c;
   if(disc<0)return Infinity;
   return c<=0?0:(-b-Math.sqrt(disc))/a;
  }
  for(const {triangle,normal,bounds} of candidates){
   if(!segmentBounds.intersectsBox(bounds))continue;
   const facing=ray.direction.dot(normal);
   if(Math.abs(facing)>1e-8){
    const toward=facing<0?1:-1, separation=start.copy(ray.origin).sub(triangle.a).dot(normal)*toward;
    const sign=edgeNormal.copy(normal).multiplyScalar(toward);
    if(separation>=-1e-7 && separation<radius){
     triangle.closestPointToPoint(ray.origin,nearest);
     if(nearest.distanceToSquared(ray.origin)<=radius*radius)checkHit(0,nearest,sign);
    }else if(separation>=radius) {
     offsetRay.origin.copy(ray.origin).addScaledVector(normal,-toward*radius);
     if(offsetRay.intersectTriangle(triangle.a,triangle.b,triangle.c,false,intersection))
      checkHit(intersection.distanceTo(offsetRay.origin),intersection,sign);
    }
   }
   if(radius<=0)continue;
   // Face offsets do not cover the rounded bevel on a finite triangle.
   // Sweep the remaining ball against all three edge cylinders and vertices.
   const vertices=[triangle.a,triangle.b,triangle.c];
   for(let i=0;i<3;i++){
    const a=vertices[i],b=vertices[(i+1)%3];
    start.copy(ray.origin).sub(a);
    const vertex=root(1,start.dot(ray.direction),start.lengthSq()-radius*radius);
    if(vertex>=0&&vertex<=distance&&vertex<first)
     checkHit(vertex,a,edgeNormal.copy(ray.at(vertex,center)).sub(a).normalize());
    along.copy(b).sub(a);const edgeLength=along.length();
    if(edgeLength<1e-8)continue;
    along.divideScalar(edgeLength);
    const startHeight=start.dot(along),dirHeight=ray.direction.dot(along);
    av.copy(start).addScaledVector(along,-startHeight);ad.copy(ray.direction).addScaledVector(along,-dirHeight);
    const tube=root(ad.lengthSq(),av.dot(ad),av.lengthSq()-radius*radius),projected=startHeight+dirHeight*tube;
    if(tube>=0&&tube<=distance&&tube<first&&projected>=0&&projected<=edgeLength){
     nearest.copy(a).addScaledVector(along,projected);
     checkHit(tube,nearest,edgeNormal.copy(ray.at(tube,center)).sub(nearest).normalize());
    }
   }
  }
  return barrier?{travel:first,normal:barrier}:undefined;
 }
}
export function isDetailSolid(name:string) {
 // Exported mesh names came from the existing Blender collections. Never turn
 // the color sea or informational outlines into invisible obstacles.
 const words=name.toLowerCase().replace(/[_-]/g,' ');
 if(/water plane|surface water|surf water|bay surface|harbor water|pacific surface|swell study|wash ·|foam|ponds|canopy|shelter belt|road centerline/.test(words))return false;
 return /plateau lod|measured.*(?:terrain|ground)|gsi terrain|gsi square ground|gsi castle ground|gsi samurai ground|gsi hotta ground|hotta .*plaster wall|hotta .*roof|street earthen banks|(?:takei|tajima|kawahara) plaster panels|saranka timbers|saranka gabled roof|mapped building|town roofs|visitor building|masonry|painted|glazing|patina|plinth|decks?|pier|lighthouse|tower|plaza|breakwater|groyne|harbor arms|public landing|walkway|toe apron|foreshore|rock ledge|rocky shelves/i.test(words);
}
export function collidableTriangles(root:Object3D,nameFilter:(mesh:Mesh)=>boolean,cellSize:number,accept?:(point:Vector3)=>boolean){
 const grid=new TriangleGrid(cellSize,accept);
 root.updateWorldMatrix(true,true);
 root.traverse(item=>{
  if(!(item instanceof Mesh)||!nameFilter(item))return;
  const pos=item.geometry.getAttribute('position'),index=item.geometry.getIndex();
  if(!pos)return;
  const point=(i:number)=>new Vector3().fromBufferAttribute(pos,index?index.getX(i):i).applyMatrix4(item.matrixWorld);
  for(let i=0,total=index?.count??pos.count;i+2<total;i+=3)grid.add(new Triangle(point(i),point(i+1),point(i+2)));
 });
 return grid;
}
export function slide(grids:readonly TriangleGrid[],origin:Vector3,delta:Vector3,radius:number){
 const result=origin.clone(),left=delta.clone();
 for(let pass=0;pass<3;pass++){
  const length=left.length();
  if(length<1e-8)break;
  const ray=new Ray(result,left.clone().divideScalar(length));
  let first:ReturnType<TriangleGrid['segment']>;
  for(const grid of grids){const hit=grid.segment(ray,length,radius);if(hit&&(!first||hit.travel<first.travel))first=hit;}
  if(!first){result.add(left);break;}
  const moved=Math.max(0,first.travel-Math.min(radius*.08,.0002));
  result.addScaledVector(ray.direction,moved);
  left.addScaledVector(ray.direction,-moved);
  const normal=left.dot(first.normal);
  if(normal<0)left.addScaledVector(first.normal,-normal);
 }
 return result;
}
