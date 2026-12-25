# 25.12.2026: на телефоне названия раундов видны вверху окна сетки при прокрутке; на компьютере и до прокрутки — как раньше. Ожидается «sticky_rounds ok» []
import os,re
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[];errs=[]
SET=re.search(r'SET="""(.*?)"""',open(os.path.join(HERE,'bracket_tall_phone.py'),encoding='utf-8').read(),re.S).group(1)
GO="""async([z,y])=>{const w=n=>new Promise(r=>setTimeout(r,n));setZoom(z);await w(250);const e=document.querySelector('.zt.zm'),sc=e.closest('.uni,.bracket');sc.scrollTop=0;await w(120);const nat=[...e.querySelectorAll('.round-title')].map(t=>t.getBoundingClientRect().top-sc.getBoundingClientRect().top);
 sc.scrollTop=y;sc.scrollLeft=40;await w(180);const s=sc.getBoundingClientRect();const T=[...e.querySelectorAll('.round-title')].map(t=>{const r=t.getBoundingClientRect(),q=t.parentElement.getBoundingClientRect();const x=(Math.max(r.left,s.left)+Math.min(r.right,s.right))/2,yy=r.top+r.height/2;const vis=r.right>s.left+20&&r.left<s.right-20&&x>0&&x<innerWidth&&yy>0&&yy<innerHeight;return{d:Math.round(r.top-s.top),left:Math.round(r.left-q.left),hit:!vis||(p=>!!p&&(t.contains(p)||t===p))(document.elementFromPoint(x,yy)),vis}});
 return{z:ZOOM,st:Math.round(sc.scrollTop),nat:Math.round(nat[0]),zfx:e.classList.contains('zfx'),bg:getComputedStyle(e.querySelector('.round-title')).backgroundColor,T}}"""
PH=dict(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True,has_touch=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def page(kw,q=''):
        pg=b.new_context(**kw).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html'+q);pg.wait_for_timeout(800);return pg
    for q in ('','?zfix=1','?zfix=2'):
        pg=page(PH,q)
        for n,f in ((32,'se'),(32,'de'),(16,'de')):
            i=pg.evaluate(SET,[n,f])
            for gonly in (0,1):
                pg.evaluate("([i,g])=>{location.hash=(g?'#g-':'#t-')+i;render()}",[i,gonly]);pg.wait_for_timeout(400)
                for z in (.5,1,1.4):
                    r=pg.evaluate(GO,[z,700]);t=(q,n,f,gonly,z)
                    if r['st']<60:continue
                    if any(abs(x['d'])>6 for x in r['T']):bad.append((t,'не вверху',r['st'],r['zfx'],[x['d'] for x in r['T']][:5]))
                    if any(not x['hit'] for x in r['T']):bad.append((t,'перекрыто'))
                    if any(abs(x['left'])>1 for x in r['T']):bad.append((t,'сдвиг вбок'))
                    if z==1 and not q and not gonly and n==32:pg.screenshot(path=f'/tmp/ud/st_{f}.png')
        pg.context.close()
    pg=page(dict(viewport={'width':1280,'height':900}));pg.evaluate(SET,[32,'de']);pg.wait_for_timeout(400)
    v=pg.evaluate("()=>getComputedStyle(document.querySelector('.round-title')).position")
    if v!='static':bad.append(('компьютер изменился',v))
    b.close()
print('sticky_rounds ok' if not bad else 'STICKY_ROUNDS FAIL %d '%len(bad)+str(bad[:14]),errs)
