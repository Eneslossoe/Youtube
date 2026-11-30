# LossoW – Kanal Paketi

LossoW kanalı (@LossoW05) için hazırlanan banner, abone/beğen animasyonu, sosyal medya animasyonu ve video introsu.
Tasarım kanalın mevcut logosuna göre yapıldı: krom/gümüş yazı, siyah zemin, kırmızı vurgu.

## 1) Kanal banner'ı — `banner/`

| Dosya | Ne işe yarar |
|---|---|
| `LossoW_banner_2560x1440.png` | YouTube'a yüklenecek banner (3,2 MB, 6 MB sınırının altında) |
| `LossoW_banner_2560x1440.jpg` | Aynısı, daha küçük dosya (PNG yüklenmezse bunu kullan) |
| `telefon_onizleme.png` | Banner'ın telefonda kanal sayfasında nasıl görüneceği |
| `guvenli_alan_rehberi.jpg` | Kırmızı kesik çizgi = telefonda görünen alan (1546×423) |

YouTube telefonda banner'ın yalnızca ortadaki **1546×423** alanını gösterir. Eski banner'da logo bu alandan
büyük olduğu için üstten ve alttan kesiliyordu. Yeni banner'da logo, "GAMING & COMMUNITY" plakası ve
sosyal medya satırı bu alanın içinde kalıyor. Bilgisayarda ve TV'de kenarlardaki metal şeritler de görünür.

**Yükleme (telefondan):** YouTube → Kanalın → **Kanalı düzenle** → banner'daki kalem/kamera simgesi → PNG'yi seç →
kırpma ekranında çerçeveyi değiştirmeden **Kaydet**.
**Yükleme (bilgisayardan):** YouTube Studio → **Özelleştirme** → **Profil** → Banner görüntüsü → **Değiştir**.

## 2) Abone ol + Beğen animasyonu — `abone-like/`

Akış: logo açılır → imleç **BEĞEN**'e tıklar (patlama efekti) → **ABONE OL** → **ABONE OLUNDU** olur → zil çalar → panel kapanır.
Süre 6,2 sn · 1920×1080 · 60 fps · ekranın alt ortasında.

| Dosya | Hangi programda |
|---|---|
| `LossoW_abone_begen_yesil_ekran.mp4` | **CapCut, VN, InShot, Alight Motion** (telefon) – yeşil ekran |
| `LossoW_abone_begen_seffaf.mov` | **Premiere Pro, DaVinci Resolve, Vegas, Final Cut, CapCut PC** – şeffaf arka plan (ProRes 4444) |
| `LossoW_abone_begen_siyah_zemin.mp4` | Yeşil ekransız, siyah zeminli MP4 – kendin kesip çıkartma yapmak için |

## 3) Kayan sosyal medya kartı — `sosyal-medya/`

Kart soldan kayarak girer ve sırayla **TikTok → Instagram → X → YouTube** gösterir; hepsinde **LossoW** yazar.
Her platformun kendi "TAKİP ET / ABONE OL" butonu ve alttaki ilerleme çubuğu vardır. Sonra sola kayıp çıkar.
Süre ≈11,5 sn · 1920×1080 · 60 fps.

| Dosya | Konum |
|---|---|
| `LossoW_sosyal_sol_alt_*` | Videonun **sol alt** köşesi |
| `LossoW_sosyal_sol_orta_*` | Videonun **sol ortası** |

Her konum için `_yesil_ekran.mp4` (telefon), `_seffaf.mov` (bilgisayar) ve `_siyah_zemin.mp4` (yeşil ekransız) var.

Not: MP4 formatı şeffaflık taşıyamaz; bu yüzden yeşil ekransız MP4'lerin zemini düz siyahtır.

## 4) Video girişi (intro) — `intro/`

Rekabetçi FPS temalı, ≈5,6 sn · 1920×1080 · 60 fps.

1. Karanlık, puslu bir harita silüeti; oyun HUD'u açılır (pusula, can/zırh, cephane, FPS/ping).
2. Nişangah sabit, kamera döner: kırmızı düşman işaretlerine 3 hızlı flick, 3 tek atış headshot.
   Hareket bulanıklığı, geri tepme, hitmarker; kill feed'e `LossoW ▸ Vortex / Nomad / Phantom` düşer, cephane 30 → 27.
3. HUD glitch ile kapanır, gerilim yükselir → flaş + sarsıntı + kıvılcımlarla krom **LossoW** logosu çarpar.
4. "GAMING & COMMUNITY" plakası açılır, `@LossoW05` yazılır, kromun üstünden ışık geçer.
5. Glitch ile siyaha kesilir (video başlangıcına temiz geçiş).

| Dosya | Ne |
|---|---|
| `LossoW_intro.mp4` | Sesli intro (silah sesleri, headshot "tink", riser, bass patlaması) |
| `LossoW_intro_sessiz.mp4` | Sessiz; kendi müziğini / efektlerini koymak için |
| `LossoW_intro_ses.wav` | Sadece ses (ayrı düzenlemek istersen) |

Sesler tamamen sentezlendi (hazır ses paketi kullanılmadı).

## Edit'te nasıl kullanılır?

**CapCut (telefon) – yeşil ekranlı MP4:**
1. Videonu aç → **Yer paylaşımı** (Overlay) → **Yer paylaşımı ekle** → `..._yesil_ekran.mp4` dosyasını seç.
2. Katmanı tam ekran yap (videonla aynı boyuta getir).
3. Katman seçiliyken **Kes / Kaldır** → **Kroma anahtarı** (Chroma key) → renk seçiciyle yeşile dokun.
4. **Yoğunluk**'u yeşil tamamen kaybolana kadar artır (genelde 15–30 arası), **Gölge**'yi biraz aç.

**Premiere / DaVinci / Vegas / Final Cut – şeffaf MOV:** dosyayı videonun üstündeki katmana sürükle. Başka işlem gerekmez.

İpucu: Abone animasyonunu videonun ilk 10–30 saniyesine veya sonuna koy. Sosyal medya kartını videonun
ortasında bir kez göstermek yeterli. İkisinin aynı anda çıkmasını istemezsen aralarında birkaç saniye bırak.

## Kaynak dosyalar — `kaynak/`

Her şey HTML/SVG ile çiziliyor ve `kaynak/build.sh` ile yeniden üretiliyor (Node + Playwright, ffmpeg, Python/Pillow gerekir).

- Kullanıcı adlarını değiştirmek için: `kaynak/brand.js` → `SOCIALS` listesi (ör. YouTube için `LossoW05`).
- Fontlar: Russo One, Exo 2, Rajdhani (SIL Open Font License). Platform ikonları: Simple Icons (CC0).
