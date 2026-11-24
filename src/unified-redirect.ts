import {legacyView} from './unified-geometry';
const target=new URL('./',location.href);
const view=legacyView(location.pathname,location.search);
if(view){target.searchParams.set('view',view);location.replace(target);}
