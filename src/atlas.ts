import { AmbientLight, Box3, Color, DirectionalLight, Group, InstancedMesh, Mesh, MeshStandardMaterial, OrthographicCamera,
  Ray, Raycaster, Scene, Vector2, Vector3, WebGLRenderer } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { Object3D } from 'three';
import {collidableTriangles,isDetailSolid} from './camera-collision';
import type {TriangleGrid} from './camera-collision';
import {freeCamera} from './free-camera';
import type { PatchFeather } from './unified-geometry';
import {cityHallOffset,patchEdge} from './unified-geometry';
import {groundTransition} from './ground-transition';
import {detailPlaces,initAtlasDetails} from './unified-detail';
import {atlasPosition,closeGroundY,DETAIL_ZOOM,legacyView,localScales,MAX_ATLAS_ZOOM,MAX_LANDMARK_ZOOM,nearDetail} from './unified-geometry';
import { coastViews, coastTarget, initMarine } from './marine';
import {fitOverviewDepth} from './orbit-depth';

interface Municipality { code: string; name: string; longitude: number; latitude: number; position: [number, number, number] }
interface Manifest { municipalities: Municipality[] }
interface AtlasUI { view: HTMLDivElement; select: HTMLSelectElement; reset: HTMLButtonElement;
  outlines: HTMLInputElement; rail: HTMLInputElement; coast: HTMLSelectElement; ocean: HTMLSelectElement; marineStatus: HTMLElement; detailStatus:HTMLElement; relief:HTMLElement; detail: HTMLParagraphElement; status: HTMLParagraphElement }

export async function mountAtlas(ui: AtlasUI) {
  const renderer = new WebGLRenderer({antialias:true, powerPreference:'low-power', alpha:false});
  renderer.localClippingEnabled=true;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.7));
  const scene = new Scene(); scene.background = new Color(0x15343a);
  scene.add(new AmbientLight(0xffffff, 1.65));
  const sun = new DirectionalLight(0xfff8db, 2);sun.position.set(-40,60,-28);scene.add(sun);
  const camera = new OrthographicCamera(-75,75,75,-75,.0005,550);
  const overviewCamera = new OrthographicCamera();
  const overviewBounds = new Box3();
  let closeOrbit=false;
  const orbitView = () => closeOrbit ? camera : fitOverviewDepth(camera,overviewCamera,overviewBounds);
  const offset = new Vector3(-72,140,115);
  camera.position.copy(offset);
  let flight:ReturnType<typeof freeCamera>|undefined;
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.maxPolarAngle = Math.PI/2-.05;
  controls.minZoom=.7; controls.maxZoom=MAX_ATLAS_ZOOM; controls.enableDamping=false; controls.update();
  let frame = 0;
  // Render only after interaction, resize, asset arrival or a layer change.
  const invalidate = () => {if(!frame)frame=requestAnimationFrame(()=>{frame=0;renderer.render(scene,flight?.active?flight.camera:orbitView())});};
  controls.addEventListener('change', invalidate);
  ui.view.append(renderer.domElement);
  const resize = () => {
    const w=ui.view.clientWidth,h=ui.view.clientHeight;if(!w||!h)return;
    const aspect=w/h; const half = Math.max(70,57/aspect);
    camera.left=-half*aspect;camera.right=half*aspect;camera.top=half;camera.bottom=-half;
    camera.updateProjectionMatrix();
    if(flight){flight.camera.aspect=aspect;flight.camera.updateProjectionMatrix();}
    renderer.setSize(w,h,false);invalidate();
  };
  const observer = new ResizeObserver(resize);observer.observe(ui.view);resize();
  const disposeOnError=()=>{observer.disconnect();controls.dispose();if(frame)cancelAnimationFrame(frame);renderer.dispose();renderer.domElement.remove()};
  const base=import.meta.env.BASE_URL;
  try {
    const [response, model] = await Promise.all([
      fetch(base+'data/atlas.json'),
      new GLTFLoader().loadAsync(base+'assets/chiba-prefecture.glb',(e)=>{
        if(e.total>0)ui.status.textContent='지형 모델 로딩 '+Math.floor(100*e.loaded/e.total)+'%';
      }),
    ]);
    if(!response.ok)throw new Error('Atlas metadata response '+response.status);
    const data: Manifest = await response.json();
    if(data.municipalities.length!==54)throw new Error('Unexpected municipality count');
    const outlines=new Group(); outlines.name='Municipal boundaries';
    const parts=new Map<string,Mesh>();
    const selected=new MeshStandardMaterial({ color:0xf1db82, emissive:0x807238, emissiveIntensity:.55, roughness:.9 });
    const findMeshes: Mesh[]=[];
    model.scene.traverse(o=>{
      if(o instanceof Mesh && typeof o.userData.city_code==='string')findMeshes.push(o);
    });
    for(const mesh of findMeshes){outlines.attach(mesh); parts.set(mesh.userData.city_code,mesh)}
    if(parts.size!==54)throw new Error('Incomplete GLB boundaries');
    scene.add(model.scene,outlines);
    // Cache the loaded atlas bounds; include the marine asset when it arrives.
    overviewBounds.setFromObject(model.scene);
    const marine=initMarine({scene,base,fallback:model.scene.getObjectByName('Ocean'),select:ui.ocean,status:ui.marineStatus,invalidate,loaded:marineRoot=>overviewBounds.expandByObject(marineRoot)});
    const baseTerrain=model.scene.getObjectByName('ChibaTerrain');
    if(!(baseTerrain instanceof Mesh))throw new Error('Missing atlas ground');
    const atlasGround=baseTerrain;
    let preferred:string|undefined;
    let cityHallFocus:'city-hall'|'city-hall-northeast'|undefined;
    let railLayer: Group | null = null;
    let railLoad: Promise<void> | null = null;
    const materials=[baseTerrain.material].flat();
    const regionalUpdates=materials.map(mat=>groundTransition(mat,'regional'));
    let activePlanes:import('three').Plane[]|null=null;
    let activePatch:PatchFeather|undefined;
    let regionalGrid:TriangleGrid|undefined;
    let detailGrid:TriangleGrid|undefined;
    let detailRoot:Object3D|undefined;
    function detailSolid(mesh:Mesh,root:Object3D){
      if(isDetailSolid(mesh.name))return true;
      for(let node=mesh.parent;node&&node!==root;node=node.parent){
        if(/^OSM_mapped_building_chunk_|^GSI_measured_.+_OSM_terrain/.test(node.name))return true;
      }
      return false;
    }
    function grids(){
      regionalGrid??=collidableTriangles(atlasGround,()=>true,1.0,point=>{
        if(activePatch&&patchEdge(point.x,point.z,activePatch)>activePatch.inset)return false;
        if(activePlanes&&activePlanes.every(plane=>plane.distanceToPoint(point)<0))return false;
        return true;
      });
      const root=atlasDetails.solidGroup;
      if(root!==detailRoot){
        detailRoot=root;
        detailGrid=root?collidableTriangles(root,mesh=>!(mesh instanceof InstancedMesh)&&detailSolid(mesh,root),atlasDetails.active?.kind==='osm'&&atlasDetails.active.minZoom!==undefined?.14:.045):undefined;
      }
      return detailGrid?[regionalGrid,detailGrid]:[regionalGrid];
    }
    let lastDetailActive=false;
    function baseRelief(detail:boolean){
      const actual=detail||!!flight?.active;
      for(const group of [model.scene,outlines,railLayer]){
        if(!group)continue;
        group.scale.y=actual?1/9:1;
        group.position.y=actual?closeGroundY(0):0;
      }
      ui.relief.textContent=actual?'1×':'9×';
    }
    const groundProbe=new Raycaster();
    function landmarkBase(x:number,z:number){
      atlasGround.updateWorldMatrix(true,false);
      groundProbe.set(new Vector3(x,5,z),new Vector3(0,-1,0));
      const y=groundProbe.intersectObject(atlasGround,false)[0]?.point.y;
      if(y===undefined)return NaN;
      return lastDetailActive||flight?.active?y:closeGroundY(y);
    }
    const atlasDetails=initAtlasDetails({scene,base,landmarkBase,changed(place,planes,state,patch){
      const detail=!!place;lastDetailActive=closeOrbit=detail;
      activePlanes=planes;activePatch=patch;
      baseRelief(detail);
      for(const update of regionalUpdates)update(patch);
      for(const mat of materials){mat.clippingPlanes=planes;mat.clipIntersection=true;}
      if(detail&&flight?.active)liftClearance(.005);
      if(detail&&!flight?.active)guardCloseOrbit();
      ui.detailStatus.textContent=state;ui.view.dataset.detail=place?.id??'';
      for(const link of document.querySelectorAll<HTMLAnchorElement>('a[data-atlas-place]')){
        if(link.dataset.atlasPlace===(place?.id==='chiba-city'&&cityHallFocus?cityHallFocus:place?.id))link.setAttribute('aria-current','location');
        else link.removeAttribute('aria-current');
      }
      outlines.visible=!detail&&ui.outlines.checked;
      invalidate();
    }});
    function updateDetail(){
      const position=flight?.active?flight.camera.position:controls.target;
      const place=nearDetail(detailPlaces,position.x,position.z,flight?.active?DETAIL_ZOOM:camera.zoom,preferred);
      const [hallX,hallZ]=atlasPosition(140.10625,35.6125);
      const [hallScaleX,,hallScaleZ]=localScales(35.6125,6378137);
      atlasDetails.setCityHallNear(place?.id==='chiba-city' &&
        (!!cityHallFocus || Math.hypot(position.x-hallX-cityHallOffset[0]*hallScaleX,
          position.z-hallZ-cityHallOffset[2]*hallScaleZ)<.29));
      void atlasDetails.set(place);
    }
    controls.addEventListener('change',()=>{
      updateDetail();
      if(!flight?.active&&lastDetailActive)guardCloseOrbit();
    });
    const placeByKey=new Map(detailPlaces.map(place=>[place.id,place]));
    function route(id?:string){
      const next=new URL(location.href);
      if(id)next.searchParams.set('view',id);else next.searchParams.delete('view');
      if(next.href!==location.href)history.pushState(null,'',next);
    }
    function moveToDetail(id:string,writeURL=true,retry=true){
      cityHallFocus=id==='city-hall'||id==='city-hall-northeast'?id:undefined;
      const place=placeByKey.get(cityHallFocus?'chiba-city':id);if(!place)return;
      preferred=place.id;const [x,z]=atlasPosition(place.longitude,place.latitude);
      const [sx,sy,sz]=localScales(place.latitude,place.localR);
      const [dx,dy,dz]=cityHallFocus?cityHallOffset:place.target??[0,0,0];
      if(prior){prior.mesh.material=prior.material;prior=null;}
      ui.select.value='';ui.coast.value='';
      const siteGround=place.kind==='landmark'?landmarkBase(x,z):0;
      const targetY=Number.isFinite(siteGround)?siteGround:0;
      controls.maxZoom=place.kind==='landmark'?MAX_LANDMARK_ZOOM:MAX_ATLAS_ZOOM;
      controls.target.set(x+dx*sx,targetY+dy*sy,z+dz*sz);
      camera.position.copy(controls.target).add(place.kind==='osm'&&place.minZoom!==undefined?new Vector3(-12,18,17).multiplyScalar(place.span/16.8):cityHallFocus==='city-hall-northeast'
        ?new Vector3(2.65,.95,-1.95)
        :new Vector3(-1.65,place.kind==='coast'?1.85:place.kind==='castle'?1.75:(place.kind==='samurai'||place.kind==='hotta')?1.35:1.12,place.kind==='campus'?-2.65:2.65));
      const width=camera.right-camera.left,height=camera.top-camera.bottom;
      camera.zoom=Math.max(place.minZoom??DETAIL_ZOOM,Math.min(width,height)/(cityHallFocus?.23:place.span));
      camera.updateProjectionMatrix();void atlasDetails.set(place,retry);controls.update();placeFlight();updateDetail();
      ui.detail.textContent=cityHallFocus==='city-hall-northeast'?'치바 시청 북동 · 기본설계 추정'
        :cityHallFocus?'치바 시청 · 千葉市役所':place.name;
      if(writeURL)route(id);invalidate();
    }
    const viewLinks=document.querySelectorAll<HTMLAnchorElement>('a[data-atlas-place]');
    viewLinks.forEach(link=>link.addEventListener('click',event=>{
      if(event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
      event.preventDefault();moveToDetail(link.dataset.atlasPlace!);
      if(matchMedia('(max-width:680px)').matches){
        ui.view.scrollIntoView({block:'start',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'});
      }
    }));
    window.addEventListener('popstate',()=>{
      const requested=legacyView(location.pathname,location.search);
      if(requested)moveToDetail(requested,false,false);else focus('');
    });
    function updateRail() {
      if (railLayer) {railLayer.visible=ui.rail.checked; invalidate(); return;}
      if (!ui.rail.checked || railLoad) return;
      ui.status.textContent='여객철도를 불러오는 중…';
      railLoad = new GLTFLoader().loadAsync(base+'assets/chiba-rail.glb').then(({scene:rail})=>{
        let count=0;
        rail.traverse((item)=>{if(item instanceof Mesh && item.userData.atlas_layer==='rail')count++});
        if(count!==2)throw new Error('Incomplete GLB rail layer');
        railLayer=rail; rail.scale.y=model.scene.scale.y;rail.position.y=model.scene.position.y;scene.add(rail); rail.visible=ui.rail.checked;
        ui.status.textContent=''; invalidate();
      }).catch(error=>{
        ui.rail.checked=false;ui.status.textContent='철도 자료를 열지 못했습니다. 다시 선택해 주세요.';
        console.error('Chiba rail loading failed:',error);
      }).finally(()=>{railLoad=null});
    }
    ui.rail.addEventListener('change',updateRail);
    for(const city of data.municipalities)ui.select.add(new Option(city.name,city.code));
    const index=new Map(data.municipalities.map(c=>[c.code,c]));
    let prior: { mesh: Mesh; material: Mesh['material'] } | null=null;
    function focus(code:string) {
      preferred=undefined;cityHallFocus=undefined;controls.maxZoom=MAX_ATLAS_ZOOM;route();ui.coast.value='';
      if(prior){prior.mesh.material=prior.material;prior=null;}
      const city=index.get(code),mesh=parts.get(code);
      controls.target.set(...(city?.position??([0,0,0] as const)));
      camera.position.copy(controls.target).add(offset);
      camera.zoom=city?3.1:1;camera.updateProjectionMatrix();controls.update();
      if(city&&mesh){prior={mesh,material:mesh.material};mesh.material=selected;}
      ui.detail.textContent=city?city.name+' · '+city.latitude.toFixed(4)+'°N, '+city.longitude.toFixed(4)+'°E':'';
      ui.select.value=city?.code??'';placeFlight();updateDetail();invalidate();
    }
    ui.select.addEventListener('change',()=>focus(ui.select.value));
    for(const [key,view] of Object.entries(coastViews))ui.coast.add(new Option(view.label,key));
    ui.coast.disabled=false;
    ui.coast.addEventListener('change',()=>{
      const key=ui.coast.value, point=coastViews[key];
      focus('');
      if(!point)return;
      controls.target.set(...coastTarget(point));camera.position.copy(controls.target).add(offset);
      camera.zoom=point.zoom;camera.updateProjectionMatrix();controls.update();
      ui.detail.textContent=point.label;ui.coast.value=key;placeFlight();invalidate();
    });
    ui.reset.addEventListener('click',()=>focus(''));
    ui.outlines.addEventListener('change',()=>{outlines.visible=!atlasDetails.active&&ui.outlines.checked;invalidate()});
    let pointer: Vector2 | null=null;
    const ray=new Raycaster();const canvas=renderer.domElement;
    const flyButton=document.querySelector<HTMLButtonElement>('#fly-camera')!;
    const flyHint=document.querySelector<HTMLElement>('#flight-hint')!;
    flight=freeCamera({canvas,viewport:ui.view,panel:document.querySelector<HTMLElement>('#flight-controls')!,
      update:()=>{updateDetail();invalidate();},grids,speed:()=>atlasDetails.active?.kind==='city'?.07:(atlasDetails.active?.kind==='town'||atlasDetails.active?.kind==='osm')?.043:atlasDetails.active?.kind==='coast'?.03:(atlasDetails.active?.kind==='landmark'||atlasDetails.active?.kind==='samurai'||atlasDetails.active?.kind==='hotta')?.008:atlasDetails.active?.kind==='castle'?.025:(atlasDetails.active?.kind==='campus'||atlasDetails.active?.kind==='square')?.018:.75});
    flight.camera.aspect=camera.right/camera.top;flight.camera.updateProjectionMatrix();
    function surfaceHeight(current:Vector3){
      const ray=new Ray(new Vector3(current.x,Math.max(current.y+.2,.7),current.z),new Vector3(0,-1,0));
      let ground=-Infinity;
      for(const grid of grids()){
        const hit=grid.segment(ray,1.5,0);
        if(hit)ground=Math.max(ground,ray.origin.y-hit.travel);
      }
      return ground;
    }
    function guardCloseOrbit(){
      // Overview orbit is hundreds of kilometres away; this guard is for low
      // close-mode eye positions over streamed terrain, not the look-at target.
      if(camera.position.y>.55)return;
      const surface=surfaceHeight(camera.position);
      if(camera.position.y<surface+.004){camera.position.y=surface+.004;camera.lookAt(controls.target);}
    }
    function liftClearance(clearance:number){
      if(!flight?.active)return;
      const eye=flight.camera.position;
      const surface=surfaceHeight(eye);
      if(eye.y<surface+clearance)eye.y=surface+clearance;
    }
    function placeFlight(){
      if(!flight?.active)return;
      const aim=controls.target.clone();
      const close=camera.zoom>=DETAIL_ZOOM;
      if(!close){aim.y=closeGroundY(aim.y);}
      const displacement=camera.position.clone().sub(controls.target).normalize().multiplyScalar(close?.3:11);
      flight.place(aim.clone().add(displacement),aim);
      liftClearance(close?.016:.22);
    }
    function flightMode(on:boolean){
      flight?.setActive(on);controls.enabled=!on;
      ui.view.dataset.camera=on?'free':'orbit';
      flyButton.setAttribute('aria-pressed',String(on));
      flyButton.textContent=on?'지도 시점으로':'자유 카메라';
      flyHint.hidden=!on;pointer=null;
      baseRelief(lastDetailActive);
      if(on)placeFlight();else{regionalGrid=undefined;detailGrid=undefined;detailRoot=undefined;ui.view.focus({preventScroll:true});}
      updateDetail();invalidate();
    }
    flyButton.disabled=false;flyButton.addEventListener('click',()=>flightMode(!flight?.active));
    canvas.addEventListener('pointerdown',e=>{if(flight?.active)return;pointer=new Vector2(e.clientX,e.clientY)});
    canvas.addEventListener('pointercancel',()=>{pointer=null});
    canvas.addEventListener('pointerup',e=>{
      if(flight?.active||!pointer||e.button!==0||Math.hypot(pointer.x-e.clientX,pointer.y-e.clientY)>6)return;
      const rect=canvas.getBoundingClientRect();
      ray.setFromCamera(new Vector2((e.clientX-rect.left)/rect.width*2-1,1-(e.clientY-rect.top)/rect.height*2),orbitView());
      const hit=outlines.visible?ray.intersectObjects< Object3D >(findMeshes,false)[0]:null;
      if(hit)focus(hit.object.userData.city_code);
      else if(marine.bed){
        const sea=ray.intersectObject(marine.bed,false)[0];
        if(sea)ui.marineStatus.textContent=marine.readDepth(sea.point.y);
      }
      pointer=null;
    });
    ui.view.addEventListener('keydown',e=>{
      if(flight?.active){if(e.key==='Escape'){e.preventDefault();flightMode(false);}return;}
      const factor=e.key==='+'?1.2:e.key==='-'?1/1.2:0;if(!factor)return;
      e.preventDefault();camera.zoom=Math.max(.7,Math.min(MAX_ATLAS_ZOOM,camera.zoom*factor));camera.updateProjectionMatrix();updateDetail();invalidate();
    });
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();ui.status.textContent='그래픽 연결이 끊겼습니다. 새로고침해 주세요.'});
    canvas.addEventListener('webglcontextrestored',()=>{ui.status.textContent='';invalidate()});
    ui.select.disabled=ui.reset.disabled=ui.outlines.disabled=ui.rail.disabled=false;
    ui.status.textContent='';ui.view.dataset.ready='true';
    const initial=legacyView(location.pathname,location.search);if(initial)moveToDetail(initial,false,false);
    invalidate();
  } catch(error) {disposeOnError();throw error;}
}
