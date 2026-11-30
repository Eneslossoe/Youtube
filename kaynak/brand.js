// LossoW ortak marka parçaları: krom yazı (SVG) + sosyal ikon bilgileri
(function () {
  let uid = 0;

  // Krom / metal görünümlü yazı. Döndürdüğü SVG <g> içeriği, verilen merkez x ve taban çizgisine göre çizilir.
  // gs=true -> yeşil ekran modu: bulanık gölge yok (anahtarlamada yeşil hale bırakmasın)
  window.chromeText = function (o) {
    const id = 'ct' + (uid++);
    const {
      text, x, y, size,
      family = "'Russo One'", weight = 400, style = 'normal',
      depth = Math.round(size * 0.06), rim = size * 0.045, outline = size * 0.11,
      spacing = 0, gs = false, anchor = 'middle'
    } = o;
    const top = y - size * 0.74, bot = y + size * 0.02;
    const t = (extra) => `<text x="${x}" y="${y}" text-anchor="${anchor}" font-family="${family}" font-weight="${weight}" font-style="${style}" font-size="${size}" letter-spacing="${spacing}" ${extra}>${text}</text>`;
    let s = `<defs>
      <linearGradient id="${id}f" gradientUnits="userSpaceOnUse" x1="0" y1="${top}" x2="0" y2="${bot}">
        <stop offset="0" stop-color="#ffffff"/><stop offset=".16" stop-color="#f3f5f8"/>
        <stop offset=".40" stop-color="#c4c9d0"/><stop offset=".49" stop-color="#7a8089"/>
        <stop offset=".515" stop-color="#363a41"/><stop offset=".56" stop-color="#5d626a"/>
        <stop offset=".70" stop-color="#b9bec6"/><stop offset=".86" stop-color="#f1f3f6"/>
        <stop offset="1" stop-color="#a7adb5"/>
      </linearGradient>
      <linearGradient id="${id}r" gradientUnits="userSpaceOnUse" x1="0" y1="${top - rim}" x2="0" y2="${bot + rim}">
        <stop offset="0" stop-color="#fbfcfd"/><stop offset=".45" stop-color="#8d939c"/>
        <stop offset=".55" stop-color="#d9dde2"/><stop offset="1" stop-color="#5c6169"/>
      </linearGradient>
      <linearGradient id="${id}e" gradientUnits="userSpaceOnUse" x1="0" y1="${top}" x2="0" y2="${bot + depth}">
        <stop offset="0" stop-color="#5a5f67"/><stop offset="1" stop-color="#1a1c20"/>
      </linearGradient>
      <filter id="${id}b" x="-5%" y="-20%" width="110%" height="140%">
        <feGaussianBlur in="SourceAlpha" stdDeviation="${size * 0.018}" result="bl"/>
        <feSpecularLighting in="bl" surfaceScale="${size * 0.03}" specularConstant="0.9" specularExponent="18" lighting-color="#ffffff" result="sp">
          <feDistantLight azimuth="240" elevation="38"/>
        </feSpecularLighting>
        <feComposite in="sp" in2="SourceAlpha" operator="in" result="sp2"/>
        <feComposite in="SourceGraphic" in2="sp2" operator="arithmetic" k1="0" k2="1" k3="0.55" k4="0"/>
      </filter>
      ${gs ? '' : `<filter id="${id}s" x="-10%" y="-30%" width="120%" height="170%"><feDropShadow dx="0" dy="${size * 0.07}" stdDeviation="${size * 0.07}" flood-color="#000" flood-opacity=".9"/></filter>`}
    </defs><g ${gs ? '' : `filter="url(#${id}s)"`}>`;
    // koyu dış kontur + derinlik
    for (let i = depth; i >= 0; i -= 2) s += `<g transform="translate(0 ${i})">${t(`fill="#0b0c0e" stroke="#0b0c0e" stroke-width="${outline}" stroke-linejoin="round"`)}</g>`;
    // metal yan yüz (ekstrüzyon)
    for (let i = depth; i >= 1; i--) s += `<g transform="translate(0 ${i})">${t(`fill="url(#${id}e)" stroke="url(#${id}e)" stroke-width="${rim}" stroke-linejoin="round"`)}</g>`;
    // gümüş kenar
    s += t(`fill="none" stroke="url(#${id}r)" stroke-width="${rim}" stroke-linejoin="round"`);
    // ön yüz
    s += t(`fill="url(#${id}f)" filter="url(#${id}b)"`);
    s += t(`fill="none" stroke="#25282e" stroke-width="${Math.max(1, size * 0.008)}" stroke-linejoin="round"`);
    return s + '</g>';
  };

  window.SOCIALS = [
    { key: 'tiktok', name: 'TIKTOK', cta: 'TAKİP ET', handle: 'LossoW' },
    { key: 'instagram', name: 'INSTAGRAM', cta: 'TAKİP ET', handle: 'LossoW' },
    { key: 'x', name: 'X', cta: 'TAKİP ET', handle: 'LossoW' },
    { key: 'youtube', name: 'YOUTUBE', cta: 'ABONE OL', handle: 'LossoW' },
  ];

  // Platform ikon karosu (kare, yuvarlak köşeli). size = px
  window.socialTile = function (key, size, opts = {}) {
    const id = 'tl' + (uid++);
    const r = size * 0.24, p = ICONS[key];
    const ic = size * 0.56, off = (size - ic) / 2, sc = ic / 24;
    const icon = (fill, dx = 0, dy = 0) => `<path d="${p}" fill="${fill}" transform="translate(${off + dx} ${off + dy}) scale(${sc})"/>`;
    let bg, fg;
    if (key === 'tiktok') {
      bg = `<rect width="${size}" height="${size}" rx="${r}" fill="#000"/>`;
      const d = size * 0.028;
      fg = icon('#25F4EE', -d, -d) + icon('#FE2C55', d, d) + icon('#fff');
    } else if (key === 'instagram') {
      bg = `<defs><radialGradient id="${id}" cx=".3" cy="1.07" r="1.3">
        <stop offset="0" stop-color="#fdf497"/><stop offset=".05" stop-color="#fdf497"/>
        <stop offset=".45" stop-color="#fd5949"/><stop offset=".6" stop-color="#d6249f"/><stop offset=".9" stop-color="#285AEB"/></radialGradient></defs>
        <rect width="${size}" height="${size}" rx="${r}" fill="url(#${id})"/>`;
      fg = icon('#fff');
    } else if (key === 'x') {
      bg = `<rect width="${size}" height="${size}" rx="${r}" fill="#000"/><rect x="1" y="1" width="${size - 2}" height="${size - 2}" rx="${r - 1}" fill="none" stroke="#3a3d44" stroke-width="2"/>`;
      fg = icon('#fff');
    } else {
      bg = `<rect width="${size}" height="${size}" rx="${r}" fill="#FF0000"/>`;
      fg = icon('#fff');
    }
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" ${opts.attrs || ''}>${bg}${fg}</svg>`;
  };

  // Tüm fontları (Türkçe karakterlerle) yükle
  window.fontsReady = function () {
    const sample = 'LossoW ĞÜŞİÖÇğüşıöç';
    return Promise.all([
      "400 40px 'Russo One'", "italic 800 40px 'Exo 2'", "italic 900 40px 'Exo 2'",
      "600 40px 'Rajdhani'", "700 40px 'Rajdhani'"
    ].map(f => document.fonts.load(f, sample))).then(() => document.fonts.ready);
  };

  // Basit deterministik rastgele (her render aynı çıksın)
  window.rng = function (seed) {
    return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  };
})();
