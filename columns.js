// The chapter's title stays on screen: captions stop under it, and it steps aside while big type crosses its place.
const chs = [...document.querySelectorAll('.ch')].map(ch => [ch, ch.querySelector('.cb'), [...ch.querySelectorAll('.pg:not(#p28, #p50), .lead, #p8 > .hang')]]);
const step = () => chs.forEach(([ch, cb, big]) => {
  const c = ch.getBoundingClientRect(); if (c.bottom < 0 || c.top > innerHeight) return;
  const t = cb.getBoundingClientRect(), top = t.top > c.top + 1 ? 0 : t.top;
  cb.classList.toggle('off', big.some(e => { const r = e.getBoundingClientRect(); return r.height && r.top < t.bottom && r.bottom > top; }));
});
const size = () => { chs.forEach(([ch, cb]) => ch.style.setProperty('--th', cb.offsetHeight + 'px')); step(); };
// A chapter's languages swap in place; you stay as far into the text as you were.
document.querySelectorAll('.cb .langs button').forEach(b => b.onclick = () => {
  const ch = b.closest('.ch'), parts = [...ch.querySelectorAll('[data-l]')], text = () => parts.find(e => e.matches('.run') && e.offsetHeight);
  const r = text().getBoundingClientRect(), y = scrollY, read = Math.min(1, Math.max(0, -r.top / r.height));
  ch.dataset.on = b.value; parts.forEach(e => e.classList.toggle('out', e.dataset.l !== b.value));
  ch.querySelectorAll('.cb .langs button').forEach(o => o.setAttribute('aria-pressed', o === b));
  size(); scrollTo(0, y + read * (text().offsetHeight - r.height));
});
addEventListener('scroll', step, { passive: true }); addEventListener('resize', size); document.fonts.ready.then(size); size();
