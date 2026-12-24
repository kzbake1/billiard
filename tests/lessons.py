# Страница «Обучение»: 6 уроков, окно с роликом, «Следующий урок», закрытие гасит ролик, пункт в меню клуба, CSP пускает YouTube. Ожидается «lessons ok» и [].
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
csp=[x['value'] for h in json.load(open(os.path.join(HERE,'..','vercel.json')))['headers'] for x in h['headers'] if x['key']=='Content-Security-Policy'][0]
IDS=['9FvgZFAsRCU','34yBVnUS9Ec','hN1TtbBk6KY','6p23zA-KdhI','CD8X51C-rgQ','8UZGmQfpHBg']
def main(r):
    q=r.fetch();h=dict(q.headers);h['content-security-policy']=csp;r.fulfill(response=q,headers=h)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'));bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    for vw,vh,mob in ((1280,900,False),(390,844,True)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script("window.__csp=[];document.addEventListener('securitypolicyviolation',e=>window.__csp.push(e.violatedDirective+' '+e.blockedURI))")
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.route('https://www.youtube-nocookie.com/**',lambda r:r.fulfill(body='<body style="background:#123">video</body>',content_type='text/html'))
        pg.route('http://localhost:8765/index.html*',main)
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900)
        pg.evaluate("location.hash='#lessons'");pg.wait_for_timeout(400)
        ck(t+'гость видит 6 уроков',pg.locator('.ls-c').count()==6 and 'Все турниры' in pg.inner_text('.z-bk'))
        ck(t+'адрес /lessons',pg.evaluate("H2P('lessons')+P2H('/lessons')")=='/lessonslessons')
        ck(t+'нет сдвига вбок',pg.evaluate('document.documentElement.scrollWidth')<=vw)
        pg.evaluate("document.querySelectorAll('.ls-ph img').forEach(i=>i.loading='eager')");pg.wait_for_timeout(500)
        ck(t+'картинки загрузились',pg.evaluate("[...document.querySelectorAll('.ls-ph img')].every(i=>i.naturalWidth===960)"))
        if os.environ.get('SHOT'):pg.screenshot(path=f"{os.environ['SHOT']}/ls_{vw}.png",full_page=True)
        pg.locator('.ls-c').first.click();pg.wait_for_timeout(300)
        for i,v in enumerate(IDS):
            s=pg.get_attribute('#modal iframe','src');ck(t+f'урок {i+1} — свой ролик',v in s and f'Урок {i+1} из 6' in pg.inner_text('.lsv-h'),s)
            if i==0:
                pg.evaluate('render()');ck(t+'перерисовка сайта не сбивает ролик',pg.locator('#modal iframe').count()==1)
                bx=pg.locator('#modal .dlg').bounding_box();ck(t+'окно помещается',bx['x']>=0 and bx['y']>=0 and bx['x']+bx['width']<=vw and bx['y']+bx['height']<=vh,bx)
                if os.environ.get('SHOT'):pg.screenshot(path=f"{os.environ['SHOT']}/lv_{vw}.png")
            if i<5:pg.click('#modal [data-act=lsPlay]');pg.wait_for_timeout(150)
        pg.click('#modal .lsv-f [data-act=close]');ck(t+'закрытие убирает ролик',pg.locator('#modal iframe').count()==0)
        pg.evaluate("(async()=>{await sb.auth.signInWithPassword({email:'club@x.kz',password:'12345678'});await loadSession();location.hash='#cabinet'})()");pg.wait_for_timeout(700)
        pg.click('.acc');pg.wait_for_timeout(200)
        if os.environ.get('SHOT'):pg.screenshot(path=f"{os.environ['SHOT']}/acc_{vw}.png")
        pg.click('.acc-dd a[href="#lessons"]');pg.wait_for_timeout(300)
        ck(t+'из меню клуба открывается',pg.locator('.ls-c').count()==6 and pg.locator('.acc-dd').count()==0 and 'Кабинет клуба' in pg.inner_text('.z-bk'))
        c=[x for x in pg.evaluate('window.__csp') if 'jsdelivr' not in x];ck(t+'CSP',not c,c[:3]);pg.context.close()
    print(('lessons ok' if not bad else 'LESSONS FAIL '+'; '.join(bad)),errs);b.close()
