# 28.12.2026: точки клуба — несколько адресов у одного клуба: столы раздельные, адрес турнира свой, обычный клуб не меняется
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read();R={}
def ck(k,v,w=True):R[k]=(v==w) or v
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    shot=lambda n:os.environ.get('SHOT') and pg.screenshot(path=f'/tmp/pt_{n}.png',full_page=True)
    w=lambda t=500:pg.wait_for_timeout(t)
    pg.goto('http://localhost:8765/index.html#cabinet');w(1200)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');w(1500)
    pg.evaluate("()=>{S.ptwOk=true;const c=club(S.session);c.address='пр. Абая, 10';c.phone='+7 700 111 22 33';c.tables=20;c.floors=[];S.tournaments=S.tournaments.filter(t=>t.clubId!==c.id);location.hash='#create';render()}");w()
    ck('один адрес — выбора нет',pg.locator('.ptw').count(),0)
    pg.evaluate("location.hash='#cabinet';UI.cabTab='z';render()");w();shot('one')
    ck('один адрес — вкладка прежняя',pg.locator('.z-tabs button.on').inner_text(),'Залы и столы')
    pg.click('[data-act=ptNew]');w();shot('new')
    pg.click('[data-act=ptSave]');ck('без названия не сохраняет',pg.inner_text('#cl-err'),'Введите название точки')
    def add(n,a,t,ph=''):
        pg.fill('#pt-name',n);pg.fill('#pt-addr',a);pg.fill('#pt-ph',ph);pg.fill('#cl-floors .fl-n',str(t));pg.click('[data-act=ptSave]');w()
    add('Точка Сатпаева','ул. Сатпаева, 20',18,'+7 701 222 33 44')
    ck('две точки',pg.evaluate("ptsOf(club(S.session)).map(p=>p.tables).join()+'/'+club(S.session).tables"),'20,18/38')
    pg.click('[data-act=ptNew]');w();add('Точка Толе би','ул. Толе би, 30',12)
    pg.click('.ptc [data-act=ptEdit]');w();pg.fill('#pt-name','Точка Абая');pg.click('[data-act=ptSave]');w(900);shot('cab')
    ck('три карточки',pg.locator('.ptc').count(),3)
    ck('записано в базу',pg.evaluate("__DB.club.find(c=>c.id===S.session).points.map(p=>p.name).join()"),'Точка Абая,Точка Сатпаева,Точка Толе би')
    def mk(t,i):
        pg.evaluate("location.hash='#create';render()");w();pg.fill('[data-w=title]',t);pg.locator('.ptw label').nth(i).click();w(200);shot('create')
        pg.fill('[data-w=race]','4');pg.click('[data-act=wSave]');w(700)
    mk('Отбор 1',0);mk('Отбор 2',1);mk('Отбор 3',1)
    T="S.tournaments.find(t=>t.title==='%s')"
    ck('адрес турнира',pg.evaluate("["+T%'Отбор 1'+","+T%'Отбор 2'+"].map(tAddr).join('|')"),'пр. Абая, 10|ул. Сатпаева, 20')
    ck('телефон точки',pg.evaluate("tPhone("+T%'Отбор 2'+")"),'+7 701 222 33 44')
    ck('столов',pg.evaluate("["+T%'Отбор 1'+","+T%'Отбор 2'+"].map(t=>tc(t).tables).join()"),'20,18')
    ck('последняя точка подставляется',pg.evaluate("ptLast(club(S.session))===ptsOf(club(S.session))[1].id"))
    ck('общие столы только в своей точке',pg.evaluate("()=>{const c=club(S.session),d=S.tournaments[0].date,p=ptsOf(c);const h=ovHTML(d,'','',p[0].id);return h.includes('Отбор 1')&&!h.includes('Отбор 2')&&ovHTML(d,'','',p[2].id)===''}"))
    # запускаем: стол 1 в двух точках не мешает, в одной точке — занят
    pg.evaluate("()=>{const mk=n=>Array.from({length:4},(_,i)=>({id:n+i,last:'Игрок'+n+i,first:'Имя',name:'Игрок'+n+i+' Имя',birth:'1990'}));['Отбор 1','Отбор 2','Отбор 3'].forEach((n,i)=>{const T=S.tournaments.find(t=>t.title===n);T.players=mk('abc'[i]);T.format='se';T.status='live';T.results={}});const T=S.tournaments.find(t=>t.title==='Отбор 1');const m=build(T).all.find(m=>m.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,live:true,done:false,ts:1,table:1,sa:0,sb:0,start:Date.now()};render()}")
    ck('стол 1 свободен в другой точке',pg.evaluate("["+T%'Отбор 1'+","+T%'Отбор 2'+"].map(t=>busyTables(t).has(1)).join()"),'true,false')
    pg.evaluate("()=>{const T=S.tournaments.find(t=>t.title==='Отбор 2');const m=build(T).all.find(m=>m.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,live:true,done:false,ts:1,table:2,sa:1,sb:0,start:Date.now()};save();render()}")
    ck('стол 2 занят в своей точке',pg.evaluate("busyTables("+T%'Отбор 3'+").has(2)"))
    # табло каждой точки своё
    u=pg.evaluate("obsUrl(obsKey(tc("+T%'Отбор 2'+")),2)");k=pg.evaluate("obsUrl(obsKey(tc("+T%'Отбор 1'+")),2)")
    ck('табло своей точки',pg.evaluate("u=>renderObs(u.split('#tablo-')[1]).includes('Имя')",u));ck('табло другой точки пустое',pg.evaluate("u=>renderObs(u.split('#tablo-')[1]).includes('Имя')",k),False)
    pg.evaluate("document.body.classList.remove('gonly','obs');document.documentElement.classList.remove('obs')")
    # смена точки: во время встреч нельзя, до начала — можно
    pg.evaluate("location.hash='#t-'+"+T%'Отбор 2'+".id;render()");w();shot('t')
    ck('адрес в шапке',pg.locator('.z-meta').inner_text().count('ул. Сатпаева, 20'),1)
    pg.evaluate("A.editT({dataset:{}})");w(300);shot('edit');pg.locator('#modal .ptw label').nth(2).click();pg.evaluate("A.saveT()");w(200)
    ck('во время встреч не сменить',pg.inner_text('#e-err').startswith('Сейчас идут встречи'))
    pg.evaluate("closeModal();location.hash='#t-'+"+T%'Отбор 3'+".id;render()");w();pg.evaluate("A.editT({dataset:{}})");w(300);pg.locator('#modal .ptw label').nth(2).click();pg.evaluate("A.ePub({dataset:{v:'1'}})");w(200)
    ck('выбор не сбился',pg.evaluate("ptSel('e-pt')===ptsOf(club(S.session))[2].id"));pg.evaluate("A.saveT()");w(400)
    ck('точка сменилась',pg.evaluate("tAddr("+T%'Отбор 3'+")"),'ул. Толе би, 30')
    # страница клуба и карточка
    pg.evaluate("location.hash='#c-'+S.session;render()");w();shot('club');ck('адреса на странице клуба',pg.locator('.cv-ad>div').count(),3);ck('точка у турнира',pg.evaluate("['Точка Абая','Точка Сатпаева','Точка Толе би'].every(n=>[...document.querySelectorAll('.cv-lv p')].some(p=>p.textContent.includes(n)))"))
    pg.evaluate("location.hash='#clubs';render()");w();ck('карточка клуба',pg.locator('.cl-pl',has_text='3 адреса').count(),1);pg.evaluate("location.hash='#home';render()");w();shot('home')
    # удаление
    pg.evaluate("location.hash='#cabinet';UI.cabTab='z';UI.cabEdit=null;render()");w();pg.locator('.ptc [data-act=ptEdit]').nth(1).click();w();pg.click('[data-act=ptAsk]');ck('с идущим турниром не удалить',pg.inner_text('#cl-err').startswith('На этой точке есть'))
    pg.evaluate("()=>{const T=S.tournaments.find(t=>t.title==='Отбор 2');for(let i=0;i<9;i++){const m=build(T).all.find(m=>['ready','live'].includes(m.state));if(!m)break;T.results[m.id]={a:m.a.id,b:m.b.id,sa:4,sb:1,done:true,live:false,ts:1,end:2}}}");pg.click('[data-act=ptAsk]');w(200);pg.click('[data-act=ptDel]');w()
    ck('после удаления адрес прошлого турнира прежний',pg.evaluate("ptsOf(club(S.session)).length+tAddr("+T%'Отбор 2'+")"),'2ул. Сатпаева, 20')
    ck('точка с кодом не выполняется',pg.evaluate("()=>{const c=club(S.session);c.points[0].name='<img src=x onerror=window.__x=1>';render();return !document.querySelector('.ptc img')&&!window.__x}"))
    if os.environ.get('SHOT'):
        pg.set_viewport_size({'width':390,'height':844});pg.evaluate("club(S.session).points[0].name='Точка Абая';render()");w();shot('m_cab');pg.evaluate("location.hash='#create';render()");w();shot('m_create');pg.evaluate("location.hash='#c-'+S.session;render()");w();shot('m_club')
        ck('нет прокрутки вбок',pg.evaluate("document.documentElement.scrollWidth"),390)
    ck('ошибки',errs+([pg.evaluate("window.__zErr")] if pg.evaluate("window.__zErr") else []),[])
bad={k:v for k,v in R.items() if v is not True};print('points ok' if not bad else bad)
