// Kullanım:
//  node render.js still <sayfa.html> <cikti.png> <genislik> <yukseklik> [sorgu]
//  node render.js anim  <sayfa.html> <kare_klasoru> <genislik> <yukseklik> <fps> [sorgu]
// Animasyon sayfaları window.DURATION (sn) ve window.renderFrame(t) tanımlar.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const [, , mode, page, out, w, h, a6, a7] = process.argv;
  const query = mode === 'still' ? (a6 || '') : (a7 || '');
  const browser = await chromium.launch();
  const p = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  p.on('pageerror', e => { console.error('Sayfa hatası:', e.message); process.exit(1); });
  await p.goto('file://' + path.resolve(page) + (query ? '?' + query : ''));
  await p.evaluate(() => window.READY);
  if (mode === 'still') {
    await p.screenshot({ path: out, omitBackground: query.includes('alpha=1') });
  } else {
    const fps = +a6;
    fs.mkdirSync(out, { recursive: true });
    const dur = await p.evaluate(() => window.DURATION);
    const n = Math.round(dur * fps);
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => window.renderFrame(t), i / fps);
      await p.screenshot({ path: path.join(out, String(i).padStart(5, '0') + '.png'), omitBackground: true });
    }
    console.log(`${n} kare yazıldı -> ${out}`);
  }
  await browser.close();
})();
