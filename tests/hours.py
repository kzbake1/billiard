# 28.12.2026: часы работы и цены клуба — «Открыто/Закрыто» по времени клуба, форма в кабинете, свои у каждой точки, напоминание через 90 дней
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read();R={}
def ck(k,v,w=True):R[k]=(v==w) or v
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    shot=lambda n:os.environ.get('SHOT') and pg.screenshot(path=f'/tmp/wh_{n}.png',full_page=True)
    w=lambda t=400:pg.wait_for_timeout(t);go=lambda h:(pg.evaluate("h=>{location.hash=h;render()}",h),w())
    pg.goto('http://localhost:8765/index.html#cabinet');w(1200)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');w(1500);pg.evaluate("S.pwOk=true")
    # расчёт времени: 28.12.2026 — понедельник; время подаём по Алматы
    st=lambda iso,x,c="{city:'Алматы'}":pg.evaluate("([i,x])=>{const o=Date.now;Date.now=()=>Date.parse(i);try{return (whSt(%s,whNorm(x))||{}).t||''}finally{Date.now=o}}"%c,[iso,x])
    G={'h':['12:00','04:00']}
    ck('ночь',st('2026-12-28T01:34+05:00',G),'Открыто до 04:00');ck('4 утра',st('2026-12-28T04:00+05:00',G),'Закрыто · откроется в 12:00');ck('полдень',st('2026-12-28T12:00+05:00',G),'Открыто до 04:00');ck('вечер',st('2026-12-28T23:59+05:00',G),'Открыто до 04:00')
    D={'h':['10:00','22:00'],'w':['11:00','23:30']};ck('день',st('2026-12-28T21:59+05:00',D),'Открыто до 22:00');ck('закрылись',st('2026-12-28T22:00+05:00',D),'Закрыто · откроется завтра в 10:00');ck('пятница вечер — завтра выходной',st('2026-12-25T22:30+05:00',D),'Закрыто · откроется завтра в 11:00');ck('суббота',st('2026-12-26T22:30+05:00',D),'Открыто до 23:30')
    N={'h':['12:00','02:00'],'w':['12:00','06:00']};ck('ночь на понедельник — по часам воскресенья',st('2026-12-28T05:00+05:00',N),'Открыто до 06:00');ck('ночь на субботу — по часам пятницы',st('2026-12-26T05:00+05:00',N),'Закрыто · откроется в 12:00')
    ck('круглосуточно',st('2026-12-28T05:00+05:00',{'h':['00:00','00:00']}),'Открыто круглосуточно');ck('Бишкек +6',st('2026-12-28T21:30+05:00',D,"{city:'Бишкек'}"),'Закрыто · откроется завтра в 10:00');ck('мусор',st('2026-12-28T05:00+05:00',{'h':['99:00','x']}),'')
    # пусто — блока нет
    go('c-'+pg.evaluate("S.session"));ck('без часов блока нет',pg.locator('.cv-op,.wh-p').count(),0)
    # форма
    go('cabinet');pg.click('[data-act=cbGo][data-to=h]');w()
    pg.fill('#wh-a','12:00');pg.click('[data-act=whSave]');ck('нужны оба времени',pg.inner_text('#wh-err'),'Укажите и открытие, и закрытие');pg.fill('#wh-b','04:00')
    for i,(t,l,h) in enumerate([('12:00 - 18:00','1650',''),('18:00-04:00','3 300',''),('VIP-кабинки','12000','6000')]):
        if i:pg.click('[data-act=whAdd]');w(100)
        r=pg.locator('.wh-r').nth(i);r.locator('.wh-rt').fill(t);r.locator('.wh-rl').fill(l);r.locator('.wh-rh').fill(h)
    pg.click('[data-act=whSave]');ck('до меньше цены',pg.inner_text('#wh-err'),'У «VIP-кабинки» цена «до» должна быть больше')
    r=pg.locator('.wh-r').nth(2);r.locator('.wh-rl').fill('6000');r.locator('.wh-rh').fill('12000');shot('form');pg.click('[data-act=whSave]');w(800)
    ck('в базе',pg.evaluate("JSON.stringify(__DB.club.find(c=>c.id===S.session).hours.all)"),'{"h":["12:00","04:00"],"p":[{"t":"12:00–18:00","lo":1650},{"t":"18:00–04:00","lo":3300},{"t":"VIP-кабинки","lo":6000,"hi":12000}]}')
    ck('перечитали форму',pg.locator('.wh-rt').nth(1).input_value(),'18:00–04:00')
    go('c-'+pg.evaluate("S.session"));shot('club');tx=pg.inner_text('.cv-side').replace('\xa0',' ').replace('\u202f',' ');ck('на странице клуба','6 000–12 000 ₸' in tx and 'Каждый день 12:00–04:00' in tx and 'Обновлено' in tx)
    go('clubs');shot('list');ck('в списке часы без цен',[pg.locator('.cl-c .wh-s').count(),pg.locator('.cl-c .wh-p').count()],[1,0])
    # у каждой точки свои
    pg.evaluate("()=>{const c=club(S.session);c.address='А 1';ptSync(c,[{id:'p1',name:'Первая',address:'А 1',tables:5,floors:[]},{id:'p2',name:'Вторая',address:'Б 2',tables:6,floors:[]}]);save()}")
    go('c-'+pg.evaluate("S.session"));ck('общие часы для точек',[pg.locator('.cv-side>.cv-op').count(),pg.locator('.cv-ad .wh-c').count()],[1,0])
    go('cabinet');pg.click('[data-act=cbGo][data-to=h]');w();pg.click('[data-act=whSame][data-v="0"]');w(200);pg.fill('#wh-a','09:00');pg.fill('#wh-b','09:00');pg.click('[data-act=whPt][data-id=p2]');w(200);pg.fill('#wh-a','10:00');pg.fill('#wh-b','23:00');pg.click('[data-act=whW]');w(200);shot('own');pg.click('[data-act=whPt][data-id=p1]');w(200);ck('черновик точки не потерялся',pg.input_value('#wh-a'),'09:00');pg.click('[data-act=whSave]');w(700)
    go('c-'+pg.evaluate("S.session"));shot('club_own');ck('часы в карточках точек',[pg.locator('.cv-ad .wh-c').count(),pg.locator('.cv-side>.cv-op').count(),pg.locator('.cv-ad>div',has_text='Первая').inner_text().count('круглосуточно')>0],[2,0,True])
    go('clubs');ck('список: сводка',pg.locator('.cl-c .wh-s').inner_text().startswith('Открыто'))
    # старые цены
    pg.evaluate("()=>{const c=club(S.session);c.hours={at:'2026-01-10',all:{p:[{t:'<img src=x onerror=window.__x=1>',lo:'1500'}]}}}");go('cabinet');ck('напоминание',pg.locator('[data-act=whOk]').count(),1);go('c-'+pg.evaluate("S.session"));w();ck('код не выполняется',pg.evaluate("!window.__x&&!document.querySelector('.wh-p img')"));go('cabinet');pg.click('[data-act=whOk]');w();ck('после «верные» ушло',pg.locator('[data-act=whOk]').count(),0)
    if os.environ.get('SHOT'):
        pg.set_viewport_size({'width':390,'height':844});pg.evaluate("()=>{const c=club(S.session);c.points=[];c.hours={at:'2026-12-28',all:{h:['12:00','04:00'],p:[{t:'12:00–18:00',lo:1650},{t:'18:00–04:00',lo:3300},{t:'VIP-кабинки',lo:6000,hi:12000}]}}}");go('c-'+pg.evaluate("S.session"));shot('m_club');go('cabinet');pg.evaluate("UI.cabTab='h';render()");w();shot('m_form');ck('вбок не едет',pg.evaluate("document.documentElement.scrollWidth"),390);go('clubs');shot('m_list')
    ck('ошибки',errs+([pg.evaluate("window.__zErr")] if pg.evaluate("window.__zErr") else []),[])
bad={k:v for k,v in R.items() if v is not True};print('hours ok' if not bad else bad)
