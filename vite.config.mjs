import { defineConfig } from 'vite';
import { resolve } from 'node:path';
export default defineConfig({ base:'./', build:{rollupOptions:{input:{atlas:resolve('index.html'),coast:resolve('coast.html'),city:resolve('city.html'),history:resolve('history.html')},output:{
  manualChunks(id){if(id.includes('/node_modules/three/'))return 'three'}
}}}});
