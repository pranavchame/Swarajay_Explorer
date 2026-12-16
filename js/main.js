'use strict';
window.SW = (() => {
  const root = new URL('../', document.currentScript.src);
  const forts = window.FORTS || [];
  const url = path => new URL(path, root).href;
  const escape = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
  const normalize = value => String(value ?? '').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const readSaved = () => { try { const saved=JSON.parse(localStorage.getItem('swarajya-saved') || '[]'); return Array.isArray(saved)?saved.filter(s=>typeof s==='string'):[]; } catch { return []; } };
  const keys = ['q','district','region','type','difficulty','sort','recommendation','collection','feature','city'];
  const byName = (a,b) => a.name.localeCompare(b.name);
  const recommendation = ['Most Recommended','Must Visit','Recommended','Visit'];
  const sorts = {
    featured: (a,b) => a.editorial_order-b.editorial_order,
    name: byName,
    district: (a,b) => a.district.localeCompare(b.district)||byName(a,b),
    grade: (a,b) => (a.difficulty_rating||6)-(b.difficulty_rating||6)||byName(a,b),
    recommendation: (a,b) => (recommendation.includes(a.recommendation)?recommendation.indexOf(a.recommendation):99)-(recommendation.includes(b.recommendation)?recommendation.indexOf(b.recommendation):99)||a.editorial_order-b.editorial_order,
    history: (a,b) => b.chapter_count-a.chapter_count||a.editorial_order-b.editorial_order
  };
  const collections = {
    unesco: f=>f.unesco,
    travel: f=>Boolean(f.duration && f.difficulty),
    mapped: f=>f.latitude!=null,
    unmapped: f=>f.latitude==null,
    photos2: f=>(f.photo_count||0)>=2,
    photos9: f=>(f.photo_count||0)>=9,
    photos_pending: f=>(f.photo_count||0)<2,
    history: f=>f.chapter_count>0
  };
  const featureMatch = {
    gate: /gate|darwa|darva|दरवाजा/i, bastion: /bastion|buruj/i, temple: /temple|shrine|mandir/i,
    water: /water|tank|reservoir|cistern|lake|pond|well/i
  };
  const query = values => {
    const terms=normalize(values.q).trim().split(/\s+/).filter(Boolean);
    const saved=new Set(readSaved());
    return forts.filter(f=>{
      const hay=normalize([f.name,f.marathi_name,...f.aliases,f.district,f.region,f.type,f.nearest_city,...f.architecture].join(' '));
      return terms.every(t=>hay.includes(t)) &&
        (!values.city || f.nearest_city===values.city) && ['district','region','type','recommendation'].every(k=>!values[k]||f[k]===values[k]) &&
        (!values.difficulty || (values.difficulty==='unknown' ? !f.difficulty : normalize(f.difficulty)===normalize(values.difficulty))) &&
        (!collections[values.collection] || collections[values.collection](f)) &&
        (!featureMatch[values.feature] || featureMatch[values.feature].test(f.architecture.join(' '))) &&
        (!values.saved || saved.has(f.slug));
    }).sort(sorts[values.sort]||sorts.featured);
  };
  const formValues = form => ({...Object.fromEntries(keys.map(k=>[k,form.elements[k]?.value||''])),saved:form.querySelector('#saved-only').checked});
  const initializeFilters = (form,fixedDistrict='') => {
    const params=new URLSearchParams(location.search);
    for (const key of keys) if (form.elements[key]) form.elements[key].value=params.get(key) || (key==='sort'?'featured':'');
    if (fixedDistrict) {form.elements.district.value=fixedDistrict;form.elements.district.disabled=true;}
    form.querySelector('#saved-only').checked=params.get('saved')==='1';
  };
  const syncQuery = values => {
    const params=new URLSearchParams(location.search);
    for(const key of keys) {
      if(values[key] && !(key==='sort'&&values[key]==='featured')) params.set(key,values[key]); else params.delete(key);
    }
    if(values.saved)params.set('saved','1');else params.delete('saved');
    const next=location.pathname+(params.size?'?'+params.toString():'')+location.hash;
    try {history.replaceState(null,'',next);} catch { /* file previews may not permit History API updates */ }
  };
  return {root,forts,url,escape,normalize,readSaved,query,formValues,initializeFilters,syncQuery};
})();
document.querySelector('.share-button')?.addEventListener('click',async()=>{
  const status=document.querySelector('#share-status');
  const link=document.querySelector('link[rel=canonical]')?.href||location.href;
  try {
    if(navigator.share) await navigator.share({title:document.title,url:link});
    else {await navigator.clipboard.writeText(link);status.textContent='Fort link copied.';}
  } catch(error) {if(error.name!=='AbortError')status.textContent='Share this address: '+link;}
});
const lightbox=document.querySelector('#lightbox');
let lightboxTrigger=null;
const photos=[...document.querySelectorAll('.gallery-open')];let photoIndex=0;
function showPhoto(index){photoIndex=(index+photos.length)%photos.length;const button=photos[photoIndex];const img=lightbox.querySelector('img');img.classList.remove('zoomed');img.src=button.dataset.image;img.alt=button.dataset.caption;lightbox.querySelector('p').textContent=`${photoIndex+1} / ${photos.length} · ${button.dataset.caption}`;}
photos.forEach((button,index)=>button.addEventListener('click',()=>{lightboxTrigger=button;showPhoto(index);lightbox.showModal();}));
lightbox?.querySelector('.lightbox-close').addEventListener('click',()=>lightbox.close());
lightbox?.querySelector('.photo-prev').addEventListener('click',()=>showPhoto(photoIndex-1));
lightbox?.querySelector('.photo-next').addEventListener('click',()=>showPhoto(photoIndex+1));
lightbox?.querySelector('.photo-zoom').addEventListener('click',()=>lightbox.querySelector('img').classList.toggle('zoomed'));
lightbox?.querySelector('.photo-fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await lightbox.requestFullscreen();}catch{lightbox.querySelector('p').textContent+=' · Fullscreen is unavailable in this browser.';}});
lightbox?.addEventListener('click',event=>{if(event.target===lightbox)lightbox.close();});
lightbox?.addEventListener('close',()=>{lightboxTrigger?.focus();if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});});
lightbox?.addEventListener('keydown',event=>{if(event.key==='ArrowRight'){event.preventDefault();showPhoto(photoIndex+1);}if(event.key==='ArrowLeft'){event.preventDefault();showPhoto(photoIndex-1);}});
let touchStart=null;lightbox?.addEventListener('touchstart',e=>{touchStart=e.changedTouches[0].clientX;},{passive:true});lightbox?.addEventListener('touchend',e=>{if(touchStart!==null&&Math.abs(e.changedTouches[0].clientX-touchStart)>55)showPhoto(photoIndex+(e.changedTouches[0].clientX<touchStart?1:-1));touchStart=null;},{passive:true});
// A local, labelled illustration replaces an unavailable image, never an unrelated fort photograph.
document.querySelectorAll('img:not(.hero-art):not(.brand img):not(.footer-brand img)').forEach(img=>img.addEventListener('error',()=>{
  if(img.dataset.fallback)return;img.dataset.fallback='true';img.removeAttribute('srcset');img.src=SW.url('assets/images/illustrations/sahyadri-600.webp');img.alt='Generic Sahyadri illustration; original photograph unavailable';
  const label=img.closest('.card-image,.fort-hero-photo')?.querySelector('.photo-label');if(label)label.textContent='Illustration · photo unavailable';
},{once:true}));
