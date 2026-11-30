# Yeni banner'ı kanal sayfası ekran görüntüsüne yerleştirip telefon önizlemesi üretir.
# Kullanım: python3 phone_preview.py <banner.png> <ekran_goruntusu.jpg> <cikti.png>
import sys
from PIL import Image, ImageDraw
banner, shot, out = sys.argv[1:4]
b = Image.open(banner).convert('RGB').crop((507, 508, 2053, 931))   # telefonda görünen güvenli alan
sc = Image.open(shot).convert('RGB')
box = (48, 288, 1108, 580)                                         # ekran görüntüsündeki banner yeri
w, h = box[2] - box[0], box[3] - box[1]
b = b.resize((w, h), Image.LANCZOS)
m = Image.new('L', (w * 4, h * 4), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius=18 * 4, fill=255)
m = m.resize((w, h), Image.LANCZOS)
sc.paste(Image.new('RGB', (w + 8, h + 8), (15, 15, 15)), (box[0] - 4, box[1] - 4))
sc.paste(b, box[:2], m)
sc.crop((0, 0, sc.width, 1180)).save(out)
