// The bar names the section you are in; a note opens at the foot of the window instead of sending you down the page.
const menu = document.getElementById('menu'), now = document.getElementById('now'), box = document.getElementById('note');
const stops = [...menu.querySelectorAll('a')].map(a => [document.querySelector(a.hash), a.textContent]);
const where = () => {
  const s = stops.filter(([e]) => e.getBoundingClientRect().top < innerHeight * 0.4).pop() || stops[0];
  if (now.textContent !== s[1]) now.textContent = s[1];
};
addEventListener('scroll', where, { passive: true }); addEventListener('resize', where); where();
menu.addEventListener('click', e => { if (e.target.closest('a')) menu.hidePopover(); });

// On a phone, text that runs on to another page of the book joins up with where it left off.
const phone = matchMedia('(max-width: 700px)');
const joins = [...document.querySelectorAll('[data-after]')].map(f => [f, document.getElementById(f.dataset.after), f.nextSibling, f.parentNode]);
const join = () => joins.forEach(([f, to, next, home]) => phone.matches ? to.after(f) : home.insertBefore(f, next));
phone.addEventListener('change', join); join();

let held = null;
const show = a => {
  const n = document.querySelector(a.hash);
  if (n.matches('.fnote') && n.offsetWidth) return;   // already beside the line
  box.innerHTML = n.innerHTML; box.hidden = false;
};
const hide = () => { held = null; box.hidden = true; };
document.querySelectorAll('.fn').forEach(a => {
  a.addEventListener('click', e => { e.preventDefault(); if (held === a) return hide(); show(a); held = a; });
  a.addEventListener('mouseenter', () => { if (!held) show(a); });
  a.addEventListener('mouseleave', () => { if (!held) hide(); });
});
addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
addEventListener('click', e => { if (held && !e.target.closest('.fn, #note')) hide(); });
