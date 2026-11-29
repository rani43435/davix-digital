// Shared behaviour: menu drawer, autoplay-when-visible videos, film lightbox, reveal on scroll.
{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

const drawer = $('#drawer');
if (drawer) {
  const setMenu = o => { drawer.classList.toggle('open', o); drawer.setAttribute('aria-hidden', String(!o)); };
  $$('[data-menu]').forEach(b => b.addEventListener('click', () => setMenu(true)));
  drawer.addEventListener('click', e => { if (e.target.closest('[data-close]')) setMenu(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
}

const vidObs = new IntersectionObserver(es => es.forEach(e => {
  const v = e.target;
  if (e.isIntersecting && !reduce && !v.dataset.paused) v.play().catch(() => {}); else v.pause();
}), {threshold: .2});
window.watchVideos = () => $$('video[data-auto]').forEach(v => { if (!v.dataset.obs) { v.dataset.obs = 1; v.muted = true; vidObs.observe(v); } });
watchVideos();

const lb = $('#lb'), lbv = $('#lbv');
if (lb) {
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-film]'); if (!b) return;
    e.preventDefault(); lbv.src = b.dataset.film; lb.classList.add('on'); lbv.muted = false; lbv.play().catch(() => {});
  });
  const close = () => { lb.classList.remove('on'); lbv.pause(); lbv.removeAttribute('src'); lbv.load(); };
  $('#lbx').addEventListener('click', close);
  lb.addEventListener('click', e => { if (e.target === lb) close(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
}

const bar = $('.bar');
if (bar) { const f = () => bar.classList.toggle('line', scrollY > 10); addEventListener('scroll', f, {passive: true}); f(); }

const rvObs = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); rvObs.unobserve(e.target); } }), {threshold: .08});
window.watchReveal = () => $$('.rv:not(.in)').forEach(el => rvObs.observe(el));
watchReveal();
}
