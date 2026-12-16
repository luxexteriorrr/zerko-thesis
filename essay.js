// The bar names the section you are in; a note opens at the foot of the window instead of sending you down the page.
const menu = document.getElementById('menu'), now = document.getElementById('now'), box = document.getElementById('note');
const stops = [...menu.querySelectorAll('a')].map(a => [document.querySelector(a.hash), a.textContent]).sort(([a], [b]) => a === b ? 0 : a.compareDocumentPosition(b) & 4 ? -1 : 1);   // as they stand on the page
const bar = document.querySelector('.bar'), open = document.getElementById('open');   // the opening screen, on phones
const where = () => {
  const first = open.getBoundingClientRect().bottom > bar.offsetHeight; bar.classList.toggle('first', first);
  const s = stops.filter(([e]) => e.offsetHeight && e.getBoundingClientRect().top < innerHeight * (innerWidth > 700 ? 0.4 : 0.2)).pop() || stops[0], t = first ? bar.querySelector('.t').textContent : s[1];
  if (now.textContent !== t) now.textContent = t;
};
addEventListener('scroll', where, { passive: true }); addEventListener('resize', where); where();
// the figure lies over the opening screen until the first scroll or tap
open.classList.toggle('cover', !scrollY); for (const on of ['scroll', 'click']) addEventListener(on, () => open.classList.remove('cover'), { once: true, passive: true });
menu.addEventListener('click', e => { if (e.target.closest('a')) menu.hidePopover(); });

// On a phone, text that runs on to another page of the book joins up with where it left off.
const phone = matchMedia('(max-width: 700px)');
const joins = [...document.querySelectorAll('[data-after]')].map(f => [f, document.getElementById(f.dataset.after), f.nextSibling, f.parentNode]);
const join = () => joins.forEach(([f, to, next, home]) => phone.matches ? to.after(f) : home.insertBefore(f, next));
phone.addEventListener('change', join); join();

// On a phone the notes run on after their chapter's last text, before the pictures that close it, and belong to the language they were written for.
const notes = [...document.querySelectorAll('.ch .fnote')].map(n => [n, n.nextSibling, n.parentNode]);
const ends = [...document.querySelectorAll('.ch:has(.fnote)')].map(ch => {
  const end = document.createElement('section'), l = ch.querySelector('.fnote').closest('[data-l]');
  end.className = 'f run notes'; if (l) end.dataset.l = l.dataset.l;
  return [end, ch, [...ch.children].filter(e => e.matches('.run:not(.alt)')).pop()];
});
const run = () => {
  if (phone.matches) { ends.forEach(([end, , last]) => last.after(end)); notes.forEach(([n, , home]) => ends.find(([, ch]) => ch.contains(home))[0].append(n)); }
  else { [...notes].reverse().forEach(([n, next, home]) => home.insertBefore(n, next)); ends.forEach(([end]) => end.remove()); }
};
phone.addEventListener('change', run); run();

let held = null;
const show = a => {
  const n = document.querySelector(a.hash);
  if (n.matches('.fnote') && n.offsetWidth) return;   // already beside the line
  box.innerHTML = n.innerHTML; box.hidden = false;
};
const hide = () => { held = null; box.hidden = true; };
document.querySelectorAll('.fn').forEach(a => {
  a.addEventListener('click', e => { if (phone.matches) return; e.preventDefault(); if (held === a) return hide(); show(a); held = a; });
  a.addEventListener('mouseenter', () => { if (!held) show(a); });
  a.addEventListener('mouseleave', () => { if (!held) hide(); });
});
addEventListener('keydown', e => { if (e.key === 'Escape') hide(); });
addEventListener('click', e => { if (held && !e.target.closest('.fn, #note')) hide(); });
