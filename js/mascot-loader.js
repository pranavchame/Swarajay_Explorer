'use strict';
(() => {
  const src=document.currentScript.dataset.mascotSrc,desktop=matchMedia('(min-width:1024px) and (pointer:fine)');
  let loaded=false,enabled=false;
  try{enabled=localStorage.getItem('swarajya-companion')==='on';}catch{}
  function paint(){
    const b=document.querySelector('[data-companion-toggle]');if(!b)return;
    b.hidden=!desktop.matches;b.setAttribute('aria-pressed',String(enabled));b.textContent='Explorer companion: '+(enabled?'On':'Off');
    document.documentElement.classList.toggle('companion-on',desktop.matches&&enabled);
    if(desktop.matches&&enabled&&!loaded){loaded=true;const script=document.createElement('script');script.src=src;document.head.append(script);}
    document.dispatchEvent(new Event('sw:companion'));
  }
  function toggle(on){enabled=on;try{localStorage.setItem('swarajya-companion',on?'on':'off');}catch{}paint();}
  document.querySelector('[data-companion-toggle]')?.addEventListener('click',()=>toggle(!enabled));
  document.addEventListener('sw:hidecompanion',()=>toggle(false));desktop.addEventListener('change',paint);paint();
})();
