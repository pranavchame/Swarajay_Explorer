'use strict';
(() => {
  const hero = document.querySelector('.atlas-hero');
  if (!hero) return;
  const choices = hero.querySelector('.scene-choices');
  const buttons = [...choices.querySelectorAll('button')];
  const photo = hero.querySelector('#scene-photo');
  let pending = 0;

  function select(button) {
    const current = ++pending;
    if (button.getAttribute('aria-pressed') === 'true') return;
    const scene = button.dataset;
    const image = new Image();
    image.sizes = '100vw';
    image.srcset = scene.thumbnail + ' 600w, ' + scene.image + ' 1280w';
    image.onload = () => {
      if (current !== pending) return;
      const error = hero.querySelector('.scene-error');
      if (error) error.remove();
      photo.srcset = image.srcset;
      photo.src = scene.image;
      photo.alt = scene.alt;
      if (window.SWMotion?.allowed() && photo.animate) {
        photo.animate([{opacity: .8}, {opacity: 1}], {duration: 260});
      }
      for (const [selector, text] of Object.entries({
        '[data-scene-name]': scene.name, '[data-scene-subject]': scene.subject,
        '[data-scene-district]': scene.district, '[data-scene-credit]': scene.artist,
        '[data-scene-license]': scene.license
      })) hero.querySelector(selector).textContent = text;
      hero.querySelector('.scene-link').href = scene.url;
      hero.querySelector('[data-scene-credit]').href = scene.source;
      hero.querySelector('[data-scene-license]').href = scene.licenseUrl;
      buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    };
    image.onerror = () => {
      if (current !== pending) return;
      let error = hero.querySelector('.scene-error');
      if (!error) {
        error = document.createElement('p');
        error.className = 'scene-error';
        error.setAttribute('role', 'status');
        choices.after(error);
      }
      error.textContent = 'Photograph unavailable. Choose another view.';
    };
    image.src = scene.image;
  }
  choices.hidden = false;
  buttons.forEach(button => button.addEventListener('click', () => select(button)));
})();
