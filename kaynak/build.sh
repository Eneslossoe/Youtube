#!/usr/bin/env bash
# Tüm çıktıları yeniden üretir: banner + abone/beğen + sosyal medya animasyonları + intro.
# Gereken: node + playwright (chromium), ffmpeg, python3 + Pillow (+ numpy intro için)
# Kullanım: ./build.sh [banner|abone|sosyal|intro|hepsi]
set -euo pipefail
cd "$(dirname "$0")"
OUT=..
TMP=${TMPDIR:-/tmp}/lossow_frames
FPS=60
SHOT=${SHOT:-}   # kanal sayfası ekran görüntüsü (telefon önizlemesi için, isteğe bağlı)
what=${1:-hepsi}

green_mp4() {  # $1 kare klasörü, $2 çıktı
  ffmpeg -loglevel error -y -f lavfi -i "color=c=0x00FF00:s=1920x1080:r=$FPS" -framerate $FPS -i "$1/%05d.png" \
    -filter_complex "[0][1]overlay=shortest=1:format=auto,format=yuv420p" \
    -c:v libx264 -preset slow -crf 14 -tune animation -movflags +faststart "$2"
}
alpha_mov() {  # $1 kare klasörü, $2 çıktı (ProRes 4444 + alfa kanalı)
  ffmpeg -loglevel error -y -framerate $FPS -i "$1/%05d.png" \
    -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 8 -vendor apl0 -qscale:v 6 "$2"
}
black_mp4() {  # $1 şeffaf MOV, $2 çıktı (siyah zeminli MP4)
  ffmpeg -loglevel error -y -f lavfi -i "color=c=black:s=1920x1080:r=$FPS" -i "$1" \
    -filter_complex "[0][1]overlay=shortest=1:format=auto,format=yuv420p" \
    -c:v libx264 -preset slow -crf 14 -tune animation -movflags +faststart "$2"
}
anim() {  # $1 sayfa, $2 sorgu, $3 çıktı adı (uzantısız)
  local d="$TMP/$(basename "$3")"
  rm -rf "$d.a" "$d.g"
  node render.js anim "$1" "$d.a" 1920 1080 $FPS "$2"
  node render.js anim "$1" "$d.g" 1920 1080 $FPS "$2${2:+&}gs=1"
  alpha_mov "$d.a" "$3_seffaf.mov"
  green_mp4 "$d.g" "$3_yesil_ekran.mp4"
  black_mp4 "$3_seffaf.mov" "$3_siyah_zemin.mp4"
  rm -rf "$d.a" "$d.g"
}

if [[ $what == banner || $what == hepsi ]]; then
  node render.js still banner.html "$OUT/banner/LossoW_banner_2560x1440.png" 2560 1440
  python3 -c "from PIL import Image; Image.open('$OUT/banner/LossoW_banner_2560x1440.png').convert('RGB').save('$OUT/banner/LossoW_banner_2560x1440.jpg', quality=95, subsampling=0)"
  node render.js still banner.html "$TMP/banner_guide.png" 2560 1440 guide=1
  python3 -c "from PIL import Image; Image.open('$TMP/banner_guide.png').convert('RGB').resize((1280,720), Image.LANCZOS).save('$OUT/banner/guvenli_alan_rehberi.jpg', quality=92)"
  if [[ -n $SHOT ]]; then python3 phone_preview.py "$OUT/banner/LossoW_banner_2560x1440.png" "$SHOT" "$OUT/banner/telefon_onizleme.png"; fi
fi
if [[ $what == abone || $what == hepsi ]]; then
  anim abone_like.html "" "$OUT/abone-like/LossoW_abone_begen"
fi
if [[ $what == sosyal || $what == hepsi ]]; then
  anim sosyal.html "pos=alt" "$OUT/sosyal-medya/LossoW_sosyal_sol_alt"
  anim sosyal.html "pos=orta" "$OUT/sosyal-medya/LossoW_sosyal_sol_orta"
fi
if [[ $what == intro || $what == hepsi ]]; then
  # Gerekenler ayrıca: numpy. Hareket bulanıklığı için alt örnekli render -> son işlem -> ses -> birleştirme
  rm -rf "$TMP/intro"; mkdir -p "$OUT/intro"
  node intro_render.js "$TMP/intro" 3
  python3 intro_post.py "$TMP/intro" "$OUT/intro/LossoW_intro_sessiz.mp4"
  python3 intro_audio.py "$OUT/intro/LossoW_intro_ses.wav"
  ffmpeg -loglevel error -y -i "$OUT/intro/LossoW_intro_sessiz.mp4" -i "$OUT/intro/LossoW_intro_ses.wav" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT/intro/LossoW_intro.mp4"
  rm -rf "$TMP/intro"
fi
echo "Bitti."
