'use strict';
(() => {
  const directory=document.querySelector('[data-directory]');
  if(!directory) return;
  const form=document.querySelector('#filters'), fixed=directory.dataset.fixedDistrict;
  const results=document.querySelector('#results'), more=document.querySelector('#load-more');
  const cache=new Map([...results.children].map(el=>[el.dataset.fort,el]));
  const e=SW.escape;
  const createCard=f=>{
    const el=document.createElement('article');
    el.className='fort-card';el.dataset.fort=f.slug;
    const href=SW.url(f.url), grade=f.difficulty_rating, image=f.image_kind==='photograph';
    const text=f.significance.length>145?f.significance.slice(0,141).replace(/\s+\S*$/,'')+'…':f.significance;
    el.innerHTML=`<a class="card-image" href="${href}"><img loading="lazy" decoding="async" src="${SW.url(f.thumbnail)}" width="600" height="400" alt="${image?e(f.name):'Landscape illustration'}"><span class="photo-label">${image?((f.photo_count||0)+' credited photo'+((f.photo_count||0)===1?'':'s')):'Illustration · photo pending'}</span></a><button class="card-save" type="button" data-save="${e(f.slug)}" data-label="${e(f.name)}" aria-pressed="false">♡</button><div class="card-body"><p class="card-location">${e(f.district)} · ${e(f.type)}</p><h3><a href="${href}">${e(f.name)}</a></h3><p>${e(text)}</p><div class="card-assessment"><span class="difficulty level-${grade||0}">${grade?'★'.repeat(grade)+'☆'.repeat(5-grade)+' '+e(f.difficulty):'Grade unverified'}</span><span class="recommendation">${e(f.recommendation)}</span></div><div class="card-bottom"><a href="${href}">Explore fort</a>${f.latitude!=null?`<a href="${SW.url('maps.html?fort='+f.slug)}">Map</a>`:''}</div></div>`;
    return el;
  };
  let limit=18, matched=[];
  function paint(){
    results.replaceChildren(...matched.slice(0,limit).map(f=>{
      if(!cache.has(f.slug)) cache.set(f.slug,createCard(f));
      return cache.get(f.slug);
    }));
    document.dispatchEvent(new Event('sw:cards'));
    document.querySelector('#results-count').textContent=`${matched.length} ${matched.length===1?'fort':'forts'} found · showing ${Math.min(limit,matched.length)}`;
    document.querySelector('#no-results').hidden=matched.length>0;
    more.hidden=matched.length<=limit;
    more.textContent=`Show more forts (${Math.max(0,matched.length-limit)} remaining)`;
    const surprise=directory.querySelector('[data-surprise]');if(surprise)surprise.disabled=!matched.length;
  }
  function filter(sync=true){
    const values=SW.formValues(form); if(fixed) values.district=fixed;
    matched=SW.query(values);limit=18;paint();
    if(sync) SW.syncQuery(values);
    const map=new URL(SW.url('maps.html'));
    for(const [key,value] of Object.entries(values)) if(value) map.searchParams.set(key,value===true?'1':value);
    directory.querySelector('.results-bar a').href=map.href;
  }
  SW.initializeFilters(form,fixed);
  form.addEventListener('input',()=>filter());form.addEventListener('submit',ev=>{ev.preventDefault();filter();});
  form.addEventListener('reset',()=>setTimeout(()=>{if(fixed)form.elements.district.value=fixed;filter();},0));
  document.querySelector('#empty-clear').addEventListener('click',()=>form.reset());
  more.addEventListener('click',()=>{const next=limit;limit+=18;paint();results.children[next]?.querySelector('a')?.focus();});
  directory.querySelector('[data-surprise]')?.addEventListener('click',()=>{if(matched.length)location.assign(SW.url(matched[Math.floor(Math.random()*matched.length)].url));});
  window.addEventListener('popstate',()=>{SW.initializeFilters(form,fixed);filter(false);});
  document.addEventListener('sw:saved',()=>{if(form.querySelector('#saved-only').checked)filter(false);});
  filter(false);
})();
