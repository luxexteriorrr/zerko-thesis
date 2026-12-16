// Captures measure.html page by page (2x), for fit.py:  node fit.cjs <folder with node_modules> <out folder>
const [, , E, O] = process.argv;
let p = require(E + '/node_modules/puppeteer-core'); p = p.default || p;
(async () => {
  const b = await p.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true });
  const g = await b.newPage(); await g.setViewport({ width: 1190, height: 900, deviceScaleFactor: 2 });
  await g.goto('http://localhost:4370/measure.html', { waitUntil: 'load' });
  await g.evaluate(() => document.fonts.ready);
  for (const n of [28, 29, 32, 33, 35, 36, 37, 38, 39, 43, 46, 47, 48, 50]) await (await g.$('#p' + n)).screenshot({ path: `${O}/w${n}.png` });
  await b.close();
})();
