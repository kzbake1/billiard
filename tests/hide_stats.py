# 25.12.2026: «Скрыть статистику» — гость видит только имя, админ всю страницу; включается галочкой в карточке игрока. Ожидается «hide_stats ok» []
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SEED="""()=>{const c=S.clubs[0],P=[...Array(4)].map((_,i)=>({id:'hs'+i,first:['Бауыржан','Иван','Пётр','Олег'][i],last:['Скрытный','Иванов','Петров','Олегов'][i],name:['Скрытный Бауыржан','Иванов Иван','Петров Пётр','Олегов Олег'][i],city:'Семей',birth:'1985',rank:'КМС',country:'Казахстан'}));
  const T={id:'hst',title:'Проба',clubId:c.id,city:'Алматы',discipline:'Московская пирамида',format:'rr',status:'live',players:P,results:{},pub:true,date:'2026-12-10'};
  for(let k=0;k<20;k++){const m=build(T).all.find(x=>x.state==='ready');if(!m)break;T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:1,done:true}}
  S.tournaments.length=0;S.tournaments.push(T)}"""
txt="()=>document.getElementById('app').innerText"
bad=[]
def ck(n,ok,info=''):
    if not ok:bad.append(n+(' ['+str(info)[:300]+']' if info!='' else ''))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    def page(host,w,pre=''):
        pg=b.new_context(viewport={'width':w,'height':900}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock+pre,content_type='application/javascript'))
        pg.route('**/functions/v1/admin',lambda r:r.fulfill(body='{"clubs":[{"id":"c-1","name":"БК «Пирамида»","city":"Алматы","email":"club@x.kz","created_at":"2026-11-20T10:00:00Z","tables":8}]}',content_type='application/json'))
        return pg
    ROW="\n;__DB.player.push({id:'hs0',merged_into:null,created_by:null,hide_stats:%s,data:{id:'hs0',first:'Бауыржан',last:'Скрытный',name:'Скрытный Бауыржан',city:'Семей',birth:'1985',rank:'КМС'}});"
    for w in (320,1280):
        pg=page('',w,ROW%'true');pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(900);pg.evaluate(SEED)
        def go(h):
            pg.evaluate("h=>{location.hash=h;render()}",h);pg.wait_for_timeout(200);return pg.evaluate(txt)
        ck('список скрытых загрузился',pg.evaluate("HIDP.has('hs0')&&HIDP.size===1"))
        t=go('p-hs0');ck('у гостя только имя','Бауыржан' in t and 'Игрок скрыл статистику' in t and not any(x in t for x in ('%','Семей','1985','КМС','Проба','матч','Достижения')),t)
        ck('ширина',pg.evaluate("document.documentElement.scrollWidth")<=w)
        t=go('p-hs1');ck('у соперника статистика есть, скрытого в соперниках нет','%' in t and 'Соперники' in t and 'Скрытный' not in t,t)
        ck('и в подсказках матчей нет','Скрытный' not in pg.evaluate("document.getElementById('app').innerHTML"))
        pg.evaluate("UI.tab='list'");t=go('t-hst')
        for tab in pg.evaluate("[...document.querySelectorAll('.tabs [data-tab]')].map(x=>x.dataset.tab)"):
            pg.click(f'.tabs [data-tab="{tab}"]');pg.wait_for_timeout(150);t=pg.evaluate(txt)
            ck('имя видно во вкладке '+tab,'Скрытный' in t or tab not in ('grid','players','list'),t)
            r=pg.evaluate("()=>{const e=[...document.querySelectorAll('tr')].filter(x=>x.querySelector('a[href=\"#p-hs0\"]'));return e.map(x=>x.innerText)}")
            for q in r:ck('в списке участников только имя',not any(x in q for x in ('Семей','1985','КМС')),q)
            r1=pg.evaluate("()=>{const e=[...document.querySelectorAll('tr')].filter(x=>x.querySelector('a[href=\"#p-hs1\"]'));return e.map(x=>x.innerText)}")
            for q in r1:ck('у остальных данные на месте','Семей' in q,q)
        pg.close()
    pg=page('admin',1280,ROW%'false');pg.goto('http://admin.localhost:8765/index.html#admin');pg.wait_for_timeout(1000)
    pg.fill('#lg-email','admin@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1300);pg.evaluate(SEED)
    pg.evaluate("location.hash='#admin/players'");pg.wait_for_timeout(500)
    def save(on):
        pg.click('[data-act=adPEdit][data-id=hs0]');pg.wait_for_timeout(200);(pg.check if on else pg.uncheck)('#ep-hs');pg.click('[data-act=adPSave]');pg.wait_for_timeout(500)
    st="()=>[__DB.player.find(x=>x.id==='hs0').hide_stats,HIDP.has('hs0'),document.getElementById('app').innerText.includes('Статистика скрыта'),document.getElementById('modal').classList.contains('open')]"
    save(True);ck('галочка включила',pg.evaluate(st)==[True,True,True,False],pg.evaluate(st))
    pg.click('a[href="#p-hs0"]');pg.wait_for_timeout(300);t=pg.evaluate(txt)
    ck('админ видит всё и пометку','%' in t and 'Статистика скрыта' in t and 'Семей' in t and pg.evaluate("document.body.classList.contains('z')"),t)
    pg.screenshot(path='/tmp/ud/hs_admin.png')
    pg.evaluate("location.hash='#admin/players'");pg.wait_for_timeout(400);pg.screenshot(path='/tmp/ud/hs_list.png');save(False);ck('галочка выключила',pg.evaluate(st)==[False,False,False,False],pg.evaluate(st))
    pg.close();pg=page('',393,ROW%'true');pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(900);pg.evaluate(SEED);pg.evaluate("location.hash='p-hs0'");pg.wait_for_timeout(300);pg.screenshot(path='/tmp/ud/hs_guest.png')
    print('hide_stats ok' if not bad else 'HIDE_STATS FAIL '+'; '.join(bad),errs);b.close()
