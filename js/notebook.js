'use strict';
(() => {
  const book=document.querySelector('#notebook'), e=SW.escape, byId=new Map(SW.forts.map(f=>[f.slug,f]));
  const read=(key)=>{try{const value=JSON.parse(localStorage.getItem('swarajya-'+key)||'[]');return Array.isArray(value)?value:[];}catch{return [];}};
  function say(message){
    let status=document.querySelector('#note-status')||document.querySelector('#share-status');
    if(!status){status=document.createElement('p');status.className='sr-feedback';status.setAttribute('role','status');document.body.append(status);}
    status.textContent=message;
  }
  function write(key,value){
    try{localStorage.setItem('swarajya-'+key,JSON.stringify(value));return true;}catch{say('This browser cannot store notebook changes.');return false;}
  }
  function switchId(key,id){
    const list=new Set(read(key));
    if(list.has(id))list.delete(id);else list.add(id);
    return write(key,[...list]);
  }
  function refresh(){
    for(const [key,selector] of [['saved','data-save'],['visited','data-visited']]){
      const selected=new Set(read(key));
      document.querySelectorAll('['+selector+']').forEach(button=>{
        const id=button.getAttribute(selector),active=selected.has(id),name=button.dataset.label||document.querySelector('main h1')?.textContent||'fort';
        button.setAttribute('aria-pressed',String(active));
        if(selector==='data-save'){
          button.setAttribute('aria-label',(active?'Unsave ':'Save ')+name);
          button.textContent=button.classList.contains('card-save')?(active?'♥':'♡'):(active?'♥ Saved fort':'♡ Save fort');
        }else button.textContent=active?'✓ Visited':'Mark visited';
      });
    }
    const marks=read('chapters');
    document.querySelectorAll('[data-chapter]').forEach(b=>{
      const active=marks.some(c=>c.id===b.dataset.chapter);
      b.textContent=active?'Bookmarked chapter':'Bookmark chapter';b.setAttribute('aria-pressed',String(active));
    });
  }
  const current=document.querySelector('[data-record]');
  if(current){
    const record={id:current.dataset.record,name:current.dataset.name};
    write('recent',[record,...read('recent').filter(r=>r?.id!==record.id)].slice(0,12));
  }
  const timeline=document.querySelector('.history-timeline');
  if(timeline) for(const entry of timeline.querySelectorAll('.history-entry')){
    const button=document.createElement('button');button.dataset.chapter=entry.id;button.className='note-chip';
    entry.querySelector('.history-content')?.append(button);
  }
  const fortLink=(id,name)=>'<a href="'+SW.url('forts/'+encodeURIComponent(id)+'/')+'">'+e(name)+'</a>';
  function links(items,empty,removeKey){
    return items.length?'<ul class="notebook-list">'+items.map(x=>'<li>'+fortLink(x.id,x.name)+(removeKey?' <button data-remove="'+removeKey+'" data-id="'+e(x.id)+'" aria-label="Remove '+e(x.name)+'">Remove</button>':'')+'</li>').join('')+'</ul>':'<p>'+e(empty)+'</p>';
  }
  function render(){
    if(!book)return;
    for(const key of ['saved','visited']){
      const rows=read(key).filter(id=>byId.has(id)).map(id=>({id,name:byId.get(id).name}));
      document.querySelector('#'+key+'-list').innerHTML=links(rows,key==='saved'?'Use the heart on a fort to save it here.':'Mark a fort as visited on its guide.',key);
    }
    document.querySelector('#recent-list').innerHTML=links(read('recent').filter(r=>byId.has(r.id)),'The fort guides you open appear here.');
    const chapters=read('chapters');
    document.querySelector('#chapter-list').innerHTML=chapters.length?'<ul class="notebook-list">'+chapters.map(c=>'<li><a href="history.html#'+encodeURIComponent(c.id)+'">'+e(c.name)+'</a> <button data-remove="chapters" data-id="'+e(c.id)+'">Remove</button></li>').join('')+'</ul>':'<p>Open the <a href="history.html">history timeline</a> and bookmark a chapter.</p>';
    const ids=read('compare').filter(id=>byId.has(id)).slice(0,3);
    const rows=[['District','district'],['Landscape','type'],['Trek grade','difficulty'],['Duration in source','duration'],['City reference','nearest_city'],['Visit recommendation','recommendation'],['Documented features','architecture'],['Historical context','significance']];
    document.querySelector('#comparison').innerHTML=ids.length?'<div class="compare-scroll" tabindex="0" aria-label="Fort comparison"><table><caption>Documented fort details</caption><thead><tr><th scope="col">Detail</th>'+ids.map(id=>'<th scope="col">'+fortLink(id,byId.get(id).name)+' <button data-remove="compare" data-id="'+e(id)+'" aria-label="Remove '+e(byId.get(id).name)+' from comparison">Remove</button></th>').join('')+'</tr></thead><tbody>'+rows.map(([label,k])=>'<tr><th scope="row">'+label+'</th>'+ids.map(id=>{let v=byId.get(id)[k];if(Array.isArray(v))v=v.join(', ');return '<td>'+e(v||'Not documented')+'</td>';}).join('')+'</tr>').join('')+'</tbody></table></div>':'<p>Select a fort to start your comparison.</p>';
    const trips=read('trips');
    document.querySelector('#trip-names').innerHTML=trips.map(t=>'<option value="'+e(t.name)+'"></option>').join('');
    document.querySelector('#trip-list').innerHTML=trips.map((t,i)=>'<article><h3>'+e(t.name)+'</h3><ul class="notebook-list">'+t.ids.filter(id=>byId.has(id)).map(id=>'<li>'+fortLink(id,byId.get(id).name)+' <button data-trip-index="'+i+'" data-id="'+e(id)+'">Remove</button></li>').join('')+'</ul></article>').join('');
  }
  function addCompare(id){
    if(!byId.has(id))return;
    const list=read('compare');
    if(list.includes(id))return;
    if(list.length>=3){say('Three forts are selected. Remove one to compare another.');return;}
    if(write('compare',[...list,id]))say('Fort added to comparison.');
  }
  if(book){
    const options=[...byId.values()].sort((a,b)=>a.name.localeCompare(b.name)).map(f=>'<option value="'+e(f.slug)+'">'+e(f.name)+' · '+e(f.district)+'</option>').join('');
    book.querySelectorAll('select[name=fort]').forEach(s=>s.innerHTML=options);
    const pending=new URLSearchParams(location.search).get('add');
    if(pending){addCompare(pending);history.replaceState(null,'',location.pathname+'#compare');}
    document.querySelector('#pick-compare').addEventListener('submit',ev=>{ev.preventDefault();addCompare(ev.target.elements.fort.value);render();});
    document.querySelector('#trip-form').addEventListener('submit',ev=>{
      ev.preventDefault();const input=ev.target.elements.trip,name=input.value.trim(),id=ev.target.elements.fort.value;
      if(!name){input.focus();say('Enter a trip name.');return;}
      const trips=read('trips');let trip=trips.find(t=>t.name.toLocaleLowerCase()===name.toLocaleLowerCase());
      if(!trip){trip={name,ids:[]};trips.push(trip);}
      if(!trip.ids.includes(id))trip.ids.push(id);
      if(write('trips',trips))say('Fort added to '+trip.name+'.');render();
    });
    render();
  }
  document.addEventListener('click',event=>{
    const b=event.target.closest('button');if(!b)return;
    if(b.hasAttribute('data-save')){if(switchId('saved',b.dataset.save)){refresh();document.dispatchEvent(new Event('sw:saved'));}}
    else if(b.dataset.visited){switchId('visited',b.dataset.visited);refresh();}
    else if(b.dataset.chapter){
      const entries=read('chapters'),id=b.dataset.chapter;
      const next=entries.some(c=>c.id===id)?entries.filter(c=>c.id!==id):[...entries,{id,name:b.closest('article').querySelector('h2').textContent}];
      write('chapters',next);refresh();
    }else if(b.dataset.remove){
      const key=b.dataset.remove,id=b.dataset.id;write(key,read(key).filter(x=>key==='chapters'?x.id!==id:x!==id));render();
    }else if(b.hasAttribute('data-trip-index')){
      const trips=read('trips'),trip=trips[Number(b.dataset.tripIndex)];
      if(trip){trip.ids=trip.ids.filter(x=>x!==b.dataset.id);write('trips',trips.filter(t=>t.ids.length));render();}
    }
  });
  const home=document.querySelector('.cinema-hero');
  if(home&&read('recent').length){
    const recent=document.createElement('section');recent.className='wrap personal-recent';
    recent.innerHTML='<h2>Pick up where you left off</h2>'+links(read('recent').slice(0,3),'');
    document.querySelector('main').append(recent);
  }
  document.addEventListener('sw:cards',refresh);
  window.addEventListener('storage',()=>{refresh();render();document.dispatchEvent(new Event('sw:saved'));});
  refresh();
})();
