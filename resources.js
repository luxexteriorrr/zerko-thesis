// The thesis's links and files, newest first, read live from its public Are.na channel (no key needed). Moved here from layersofglory.net.
const board = document.getElementById('board');
const clean = t => new DOMParser().parseFromString(String(t), 'text/html').body.textContent.replace('&emdash;', '—');   // titles arrive HTML-encoded
const entry = b => {
  const url = [b.source?.url, b.attachment?.url].find(u => /^https?:/.test(u)) || `https://www.are.na/block/${b.id}`;
  const a = Object.assign(document.createElement('a'), { href: url, target: '_blank', rel: 'noopener' });
  const pic = a.appendChild(Object.assign(document.createElement('span'), { className: 'pic' }));
  if (b.image) pic.append(Object.assign(new Image(), { loading: 'lazy', alt: '', src: b.image.display.url }));
  const line = (c, t) => a.append(Object.assign(document.createElement('span'), { className: c, textContent: t }));
  line('name', clean(b.title || b.generated_title || 'Untitled')); line('host', b.source?.url ? new URL(url).hostname.replace(/^www\./, '') : 'Are.na');
  return a;
};
(async () => {
  try {
    for (let n = 1, last; !last; n++) {   // a hundred at a time, each shown as it comes
      const r = await fetch(`https://api.are.na/v2/channels/mres-thesis-typedesign/contents?per=100&page=${n}&direction=desc`); if (!r.ok) throw r.status;
      const { contents } = await r.json(); last = contents.length < 100;
      board.append(...contents.filter(b => b.class !== 'Channel').map(entry));
    }
  } catch { if (!board.children.length) board.textContent = 'Could not load the resources. Try again later.'; }
})();
