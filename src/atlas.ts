import { AmbientLight, Color, DirectionalLight, Group, Mesh, MeshStandardMaterial, OrthographicCamera,
  Raycaster, Scene, Vector2, Vector3, WebGLRenderer } from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { Object3D } from 'three';
import {groundTransition} from './ground-transition';
import {detailPlaces,initAtlasDetails} from './unified-detail';
import {atlasPosition,closeGroundY,DETAIL_ZOOM,legacyView,localScales,MAX_ATLAS_ZOOM,nearDetail} from './unified-geometry';
import { coastViews, coastTarget, initMarine } from './marine';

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
  const offset = new Vector3(-72,140,115);
  camera.position.copy(offset);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.maxPolarAngle = Math.PI/2-.05;
  controls.minZoom=.7; controls.maxZoom=MAX_ATLAS_ZOOM; controls.enableDamping=false; controls.update();
  let frame = 0;
  // Render only after interaction, resize, asset arrival or a layer change.
  const invalidate = () => {if(!frame)frame=requestAnimationFrame(()=>{frame=0;renderer.render(scene,camera)});};
  controls.addEventListener('change', invalidate);
  ui.view.append(renderer.domElement);
  const resize = () => {
    const w=ui.view.clientWidth,h=ui.view.clientHeight;if(!w||!h)return;
    const aspect=w/h; const half = Math.max(70,57/aspect);
    camera.left=-half*aspect;camera.right=half*aspect;camera.top=half;camera.bottom=-half;
    camera.updateProjectionMatrix();renderer.setSize(w,h,false);invalidate();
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
    const marine=initMarine({scene,base,fallback:model.scene.getObjectByName('Ocean'),select:ui.ocean,status:ui.marineStatus,invalidate});
    const baseTerrain=model.scene.getObjectByName('ChibaTerrain');
    if(!(baseTerrain instanceof Mesh))throw new Error('Missing atlas ground');
    let preferred:string|undefined;
    let railLayer: Group | null = null;
    let railLoad: Promise<void> | null = null;
    const materials=[baseTerrain.material].flat();
    const regionalUpdates=materials.map(mat=>groundTransition(mat,'regional'));
    const atlasDetails=initAtlasDetails({scene,base,changed(place,planes,state,patch){
      const detail=!!place;
      // At close range remove the overview-only elevation bias and exaggeration.
      // Both local assets and the nearby regional terrain use the same 1:1 datum.
      for(const group of [model.scene,outlines,railLayer]){
        if(!group)continue;
        group.scale.y=detail?1/9:1;
        group.position.y=detail?closeGroundY(0):0;
      }
      for(const update of regionalUpdates)update(patch);
      for(const mat of materials){mat.clippingPlanes=planes;mat.clipIntersection=true;}
      ui.relief.textContent=detail?'1×':'9×';
      ui.detailStatus.textContent=state;ui.view.dataset.detail=place?.id??'';
      for(const link of document.querySelectorAll<HTMLAnchorElement>('a[data-atlas-place]')){
        if(link.dataset.atlasPlace===place?.id)link.setAttribute('aria-current','location');
        else link.removeAttribute('aria-current');
      }
      outlines.visible=!detail&&ui.outlines.checked;
      invalidate();
    }});
    function updateDetail(){
      const place=nearDetail(detailPlaces,controls.target.x,controls.target.z,camera.zoom,preferred);
      void atlasDetails.set(place);
    }
    controls.addEventListener('change',updateDetail);
    const placeByKey=new Map(detailPlaces.map(place=>[place.id,place]));
    function route(id?:string){
      const next=new URL(location.href);
      if(id)next.searchParams.set('view',id);else next.searchParams.delete('view');
      if(next.href!==location.href)history.pushState(null,'',next);
    }
    function moveToDetail(id:string,writeURL=true,retry=true){
      const place=placeByKey.get(id);if(!place)return;
      preferred=id;const [x,z]=atlasPosition(place.longitude,place.latitude);
      const [sx,sy,sz]=localScales(place.latitude,place.localR);
      const [dx,dy,dz]=place.target??[0,0,0];
      if(prior){prior.mesh.material=prior.material;prior=null;}
      ui.select.value='';ui.coast.value='';
      controls.target.set(x+dx*sx,dy*sy,z+dz*sz);
      camera.position.copy(controls.target).add(new Vector3(-1.65,place.kind==='coast'?1.85:1.12,2.65));
      const width=camera.right-camera.left,height=camera.top-camera.bottom;
      camera.zoom=Math.max(DETAIL_ZOOM,Math.min(width,height)/place.span);
      camera.updateProjectionMatrix();void atlasDetails.set(place,retry);controls.update();
      ui.detail.textContent=place.name;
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
      preferred=undefined;route();ui.coast.value='';
      if(prior){prior.mesh.material=prior.material;prior=null;}
      const city=index.get(code),mesh=parts.get(code);
      controls.target.set(...(city?.position??([0,0,0] as const)));
      camera.position.copy(controls.target).add(offset);
      camera.zoom=city?3.1:1;camera.updateProjectionMatrix();controls.update();
      if(city&&mesh){prior={mesh,material:mesh.material};mesh.material=selected;}
      ui.detail.textContent=city?city.name+' · '+city.latitude.toFixed(4)+'°N, '+city.longitude.toFixed(4)+'°E':'';
      ui.select.value=city?.code??'';updateDetail();invalidate();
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
      ui.detail.textContent=point.label;ui.coast.value=key;invalidate();
    });
    ui.reset.addEventListener('click',()=>focus(''));
    ui.outlines.addEventListener('change',()=>{outlines.visible=!atlasDetails.active&&ui.outlines.checked;invalidate()});
    let pointer: Vector2 | null=null;
    const ray=new Raycaster();const canvas=renderer.domElement;
    canvas.addEventListener('pointerdown',e=>{pointer=new Vector2(e.clientX,e.clientY)});
    canvas.addEventListener('pointercancel',()=>{pointer=null});
    canvas.addEventListener('pointerup',e=>{
      if(!pointer||e.button!==0||Math.hypot(pointer.x-e.clientX,pointer.y-e.clientY)>6)return;
      const rect=canvas.getBoundingClientRect();
      ray.setFromCamera(new Vector2((e.clientX-rect.left)/rect.width*2-1,1-(e.clientY-rect.top)/rect.height*2),camera);
      const hit=outlines.visible?ray.intersectObjects< Object3D >(findMeshes,false)[0]:null;
      if(hit)focus(hit.object.userData.city_code);
      else if(marine.bed){
        const sea=ray.intersectObject(marine.bed,false)[0];
        if(sea)ui.marineStatus.textContent=marine.readDepth(sea.point.y);
      }
      pointer=null;
    });
    ui.view.addEventListener('keydown',e=>{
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
