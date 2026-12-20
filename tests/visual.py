# Проверка «по картинке»: снимает главные экраны (компьютер и телефон) и сравнивает с эталоном.
#   python3 tests/visual.py           — сравнить с эталоном (tests/visual/base), отличия — в tests/visual/out
#   python3 tests/visual.py --update  — принять текущий вид как новый эталон (только когда изменение задумано)
#   python3 tests/visual.py home_d     — снять/сравнить только экраны, в имени которых есть «home_d»
# Ожидается «visual ok». Нужен сервер тестовой копии: cd site_t && python3 -m http.server 8765
import sys, os, json, shutil
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
BASE, OUT = os.path.join(HERE, 'visual', 'base'), os.path.join(HERE, 'visual', 'out')
UPDATE = '--update' in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith('--')]
URL = 'http://localhost:8765/index.html'
mock = open(os.path.join(HERE, 'mock.js')).read()
FONT_TOL = 0.002   # доля пикселей, которую считаем шумом (сглаживание шрифтов)

INIT = r"""
(()=>{let s=20261202;Math.random=function(){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const T0=Date.parse('2026-12-02T15:00:00+05:00'),R=Date;let k=0;
 class D extends R{constructor(...a){if(a.length)super(...a);else super(T0+(k++))}static now(){return T0+(k++)}}D.parse=R.parse;D.UTC=R.UTC;window.Date=D;})();
"""
CSS = "*,*::before,*::after{transition:none!important;animation:none!important;caret-color:transparent!important}"

FIX = r"""
(()=>{if(window.__fx)return;window.__fx=1;
 const N=[['Айдан','Сейткали'],['Ернар','Чимбаев'],['Тимур','Эринбетов'],['Азамат','Нурланов'],['Дамир','Оспанов'],['Арман','Жумабаев'],['Нурлан','Сейтов'],['Бекзат','Абенов'],
  ['Данияр','Касымов'],['Алибек','Еркешбай'],['Руслан','Ахметов'],['Санжар','Ибраев'],['Мейрам','Толеуов'],['Асхат','Мусин'],['Олжас','Нурмаганбет'],['Ержан','Кенжебаев']];
 const cid=S.session||((S.clubs||[])[0]||{}).id||'c-1';
 const P=(n,k)=>N.slice(0,n).map(([f,l],i)=>({id:'v'+i,first:f,last:l,name:l+' '+f,city:'Алматы',club:'Ливерпуль',rank:i%5?'б/р':'КМС',sex:'М',no:i+1}));
 const base={clubId:cid,discipline:'Московская пирамида',po2:1,bv:2,raceTo:3,pub:true,city:'Алматы',results:{}};
 const t1=Object.assign({},base,{id:'vt1',title:'Турнир ливерпуль среда',format:'de',playoff:'auto',status:'live',drawn:true,date:'2026-12-02',players:P(16)});simulate(t1,12);
 const b=build(t1);const r=b.all.find(m=>m.state==='ready');if(r)t1.results[r.id]={a:r.a.id,b:r.b.id,sa:1,sb:0,live:true,table:3,start:Date.now()};
 const t2=Object.assign({},base,{id:'vt2',title:'Кубок ноября',format:'se',playoff:'auto',status:'done',drawn:true,date:'2026-11-28',players:P(8)});simulate(t2,99);
 const t3=Object.assign({},base,{id:'vt3',title:'Турнир пятница',format:'de',playoff:'auto',status:'reg',drawn:false,date:'2026-12-05',players:P(5)});
 S.tournaments=S.tournaments.filter(t=>!/^vt/.test(t.id)).concat([t1,t2,t3]);render()})()
"""

def login(pg, who='club'):
    pg.goto(URL + '#cabinet'); pg.wait_for_timeout(900)
    pg.fill('#lg-email', who + '@x.kz'); pg.fill('#lg-pass', '12345678'); pg.press('#lg-pass', 'Enter'); pg.wait_for_timeout(1200)
    pg.evaluate("S.pwOk=true")

def go(pg, js, wait=500):
    pg.evaluate(js); pg.wait_for_timeout(wait)

# (имя, вход: None|'club'|'admin', телефон?, действия JS по шагам)
SCREENS = [
 ('calendar', None, ["location.hash='#calendar';scrollTo(0,0)"]),
 ('home', None, ["location.hash='#home';scrollTo(0,0)"]),
 ('grid', None, ["location.hash='#t-vt1'", "UI.tab['vt1']='grid';render();scrollTo(0,0)"]),
 ('result', None, ["location.hash='#t-vt2'", "UI.tab['vt2']='result';render();scrollTo(0,0)"]),
 ('people', None, ["location.hash='#t-vt2'", "UI.tab['vt2']='people';render();scrollTo(0,0)"]),
 ('player', None, ["location.hash='#p-v0';scrollTo(0,0)"]),
 ('price', None, ["location.hash='#price';scrollTo(0,0)"]),
 ('cabinet', 'club', ["location.hash='#cabinet';UI.cabTab='t';render();scrollTo(0,0)"]),
 ('clubmenu', 'club', ["location.hash='#cabinet';UI.cabTab='m';render();scrollTo(0,0)"]),
 ('newt', 'club', ["location.hash='#cabinet';UI.cabTab='t';render()", "document.querySelector('[data-act=newT]').click()"]),
 ('reg', 'club', ["location.hash='#t-vt3'", "UI.tab['vt3']='people';render();scrollTo(0,0)"]),
 ('draw', 'club', ["location.hash='#t-vt3'", "UI.tab['vt3']='people';render()", "A.drawOpen&&A.drawOpen({dataset:{}})"]),
 ('ogrid', 'club', ["location.hash='#t-vt1'", "UI.tab['vt1']='grid';render();scrollTo(0,0)"]),
 ('tables', 'club', ["location.hash='#t-vt1'", "UI.tab['vt1']='tables';render();scrollTo(0,0)"]),
 ('pult', 'club', ["location.hash='#t-vt1'", "UI.tab['vt1']='grid';render()", "(()=>{const m=build(CUR.T).all.find(m=>m.state==='live');document.querySelector('[data-mid=\"'+m.id+'\"]').click()})()"]),
 ('pultdone', 'club', ["location.hash='#t-vt1'", "UI.tab['vt1']='grid';render()", "(()=>{const m=build(CUR.T).all.find(m=>m.state==='done');document.querySelector('[data-mid=\"'+m.id+'\"]').click()})()"]),
 ('late', 'club', ["location.hash='#t-vt1'", "UI.tab['vt1']='people';render();scrollTo(0,0)"]),
 ('editp', 'club', ["location.hash='#t-vt3'", "UI.tab['vt3']='people';render()", "A.editP({dataset:{id:'v0'}})"]),
 ('oresult', 'club', ["location.hash='#t-vt2'", "UI.tab['vt2']='result';render();scrollTo(0,0)"]),
 ('admin', 'admin', ["location.hash='#admin'"]),
 ('aplayers', 'admin', ["location.hash='#admin/players'"]),
]
VIEWS = [('d', {'width': 1280, 'height': 900}, 1, False), ('m', {'width': 393, 'height': 852}, 2, True)]
VW = [a[7:] for a in sys.argv[1:] if a.startswith('--view=')]  # all.sh: --view=d / --view=m параллельно
if VW: VIEWS = [v for v in VIEWS if v[0] in VW]

def diff(a, b):
    A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    if A.size != B.size: return 1.0, None
    d = ImageChops.difference(A, B).convert('L').point(lambda v: 255 if v > 40 else 0)
    bb = d.getbbox()
    if not bb: return 0.0, None
    return sum(1 for v in d.getdata() if v) / (A.size[0] * A.size[1]), bb

os.makedirs(BASE, exist_ok=True)
if not ONLY and not VW: shutil.rmtree(OUT, ignore_errors=True)  # частичный прогон (all.sh гонит половины параллельно) — папку не чистим
os.makedirs(OUT, exist_ok=True)
bad, made, errs = [], [], []
with sync_playwright() as p:
    br = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--font-render-hinting=none', '--disable-lcd-text'],
                           env={'LANG': 'ru_RU.UTF-8', 'LC_ALL': 'ru_RU.UTF-8', 'TZ': 'Asia/Almaty'})
    for vk, vp, dsf, mob in VIEWS:
        for who in (None, 'club', 'admin'):
            todo = [s for s in SCREENS if s[1] == who and (not ONLY or any(o in s[0] + '_' + vk for o in ONLY))]
            if not todo: continue
            for name, _, steps in todo:
                ctx = br.new_context(viewport=vp, device_scale_factor=dsf, is_mobile=mob, has_touch=mob, locale='ru-RU', timezone_id='Asia/Almaty')
                ctx.add_init_script(INIT)
                pg = ctx.new_page(); pg.on('pageerror', lambda e, n=name: errs.append(n + ': ' + str(e)))
                pg.route('**/supabase-js@*/**', lambda r: r.fulfill(body=mock, content_type='application/javascript'))
                pg.route('**/functions/v1/admin', lambda r: r.fulfill(body=json.dumps({'clubs': [{'id': 'c-1', 'name': 'БК «Пирамида»', 'city': 'Алматы', 'email': 'club@x.kz', 'created_at': '2026-11-20T10:00:00Z', 'tables': 8}]}), content_type='application/json'))
                if who: login(pg, who)
                else: pg.goto(URL); pg.wait_for_timeout(900)
                pg.add_style_tag(content=CSS)
                go(pg, FIX, 400)
                for js in steps: go(pg, js)
                pg.mouse.move(0, 0); pg.wait_for_timeout(250)
                fn = f'{name}_{vk}.png'; cur = os.path.join(OUT, fn); pg.screenshot(path=cur)
                ctx.close()
                ref = os.path.join(BASE, fn)
                if UPDATE or not os.path.exists(ref):
                    shutil.copy(cur, ref); made.append(fn); continue
                r, bb = diff(ref, cur)
                if r > FONT_TOL:
                    bad.append(f'{fn}: изменилось {r*100:.2f}% экрана' + (f', область {bb}' if bb else ', другой размер'))
                    A = Image.open(ref).convert('RGB'); B = Image.open(cur).convert('RGB')
                    w = A.width + B.width + 20; h = max(A.height, B.height); s = Image.new('RGB', (w, h), 'white'); s.paste(A, (0, 0)); s.paste(B, (A.width + 20, 0))
                    s.save(os.path.join(OUT, 'DIFF_' + fn))
    br.close()
if made: print('эталон обновлён:', len(made), 'экранов')
for x in bad: print('ОТЛИЧИЕ', x)
for e in errs: print('ОШИБКА', e)
print('visual', 'ok' if not bad and not errs else 'FAIL', f'({len(SCREENS)*len(VIEWS)} экранов)')
