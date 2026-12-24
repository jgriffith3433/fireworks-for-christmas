/* the start of everything. For now: enough to look at single pictures */
const VER='';
const STILL=location.search.includes('stills');
async function boot(){
  if(!gl){document.body.className='no';return}
  makePost();makeFire();fireBuffers();makeCity();knitSweaters();makePeople();makeKit();uploadKit();makeShade();await loadCast();
  for(const p of PROGS)p.done();
  setWorldTimes(worldTime);window.READY=1;
}
window.still=(T,w,h)=>{cv.width=w;cv.height=h;render(T,w,h);gl.finish();return cv.toDataURL('image/jpeg',.93)};
boot().catch(e=>{console.error(e.stack||e);throw e});
