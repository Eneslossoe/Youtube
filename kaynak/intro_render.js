// Intro karelerini hareket bulanıklığı için alt örneklerle render eder.
// Kullanım: node intro_render.js <cikti_klasoru> [paralel_sayfa=3]
// Çıktı: <klasor>/<kare>_<altörnek>.png + meta.json (kare başına alt örnek sayısı ve son işlem ayarları)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
(async () => {
  const out = process.argv[2], par = +(process.argv[3] || 3);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const open = async () => {
    const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
    p.on('pageerror', e => { console.error('Sayfa hatası:', e.message); process.exit(1); });
    await p.goto('file://' + path.resolve(__dirname, 'intro.html'));
    await p.evaluate(() => window.READY);
    return p;
  };
  const pages = await Promise.all(Array.from({ length: par }, open));
  const { fps, duration } = await pages[0].evaluate(() => TL);
  const N = Math.round(duration * fps), SHUTTER = 0.5;   // 180° obtüratör
  const meta = new Array(N);
  let next = 0, shots = 0;
  await Promise.all(pages.map(async p => {
    while (next < N) {
      const i = next++;
      const t = i / fps;
      const { n, post } = await p.evaluate(t => ({ n: window.samples(t), post: window.post(t) }), t);
      for (let k = 0; k < n; k++) {
        const tk = t + ((k + 0.5) / n - 0.5) * SHUTTER / fps;
        await p.evaluate(x => window.renderFrame(x), tk);
        await p.screenshot({ path: path.join(out, `${String(i).padStart(5, '0')}_${k}.png`) });
        shots++;
      }
      meta[i] = { n, ...post };
    }
  }));
  fs.writeFileSync(path.join(out, 'meta.json'), JSON.stringify({ fps, frames: meta }));
  console.log(`${N} kare, ${shots} alt örnek -> ${out}`);
  await browser.close();
})();
