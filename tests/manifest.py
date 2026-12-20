# Файл приложения (manifest) — основа для установки на телефон и для упаковки в магазины. Ожидается «manifest ok».
import os,json
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[]
def ck(n,ok,info=''):
    if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
html=open(os.path.join(R,'index.html'),encoding='utf-8').read()
ck('страница ссылается на manifest',html.count('<link rel="manifest" href="/manifest.webmanifest">')==1)
m=json.load(open(os.path.join(R,'manifest.webmanifest'),encoding='utf-8'))
ck('название и короткое название',m.get('short_name')=='kazbilliard' and 'kazbilliard' in m.get('name',''),m.get('name'))
ck('запуск с главной, на весь экран',m.get('start_url')=='/' and m.get('scope')=='/' and m.get('display')=='standalone' and m.get('id')=='/')
ck('язык и цвета',m.get('lang')=='ru' and m.get('background_color')=='#FFFFFF' and m.get('theme_color')=='#FFFFFF')
txt=json.dumps(m,ensure_ascii=False).lower()
for w in ('прямом эфире','с телефона','на русском'):ck('нет запрещённых слов: '+w,w not in txt)
sizes=set();mask=False
for ic in m.get('icons',[]):
    f=os.path.join(R,ic['src'].lstrip('/'));ck('иконка есть: '+ic['src'],os.path.exists(f))
    if os.path.exists(f):
        im=Image.open(f);ck('размер иконки '+ic['src'],'%dx%d'%im.size==ic['sizes'],im.size);sizes.add(ic['sizes'])
        if ic.get('purpose')=='maskable':
            mask=True;rgb=im.convert('RGB');ck('маскируемая иконка залита синим до краёв',all(rgb.getpixel(p)==(22,103,255) for p in ((0,0),(511,0),(0,511),(511,511),(256,6))),rgb.getpixel((0,0)))
            ck('знак маскируемой иконки внутри безопасной зоны',all(rgb.getpixel(p)==(22,103,255) for p in ((256,60),(256,452),(60,256),(452,256))))
ck('есть иконки 192 и 512 и маскируемая',{'192x192','512x512'}<=sizes and mask)
print('manifest ok' if not bad else 'MANIFEST FAIL '+'; '.join(bad))
