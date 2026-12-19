# Имя и фамилия игрока всегда с заглавной буквы: при вводе, при загрузке из файла и для уже сохранённых записей. Ожидается «capname ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_context(viewport={'width':1280,'height':900}).new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900)
    bad=[]
    def ck(n,got,exp):
        if got!=exp:bad.append(f'{n}: {got!r} вместо {exp!r}')
    # сама функция
    for a,e in [('жакенов','Жакенов'),('ли','Ли'),(' нур-султан  ','Нур-Султан'),('әлия','Әлия'),('али оглы','Али оглы'),('Иванов','Иванов'),('smith','Smith'),('','')]:
        ck('capNm '+a,pg.evaluate("x=>capNm(x)",a),e)
    # уже сохранённые записи: из базы приходят строчными — на сайте с заглавной
    ck('из базы',pg.evaluate("()=>{const t=tFromRow({id:'zz1',club_id:'c-1',data:{title:'т',players:[{id:'a1',first:'вилан',last:'ли',name:'ли вилан',city:'алматы'}]}});const p=t.players[0];return p.first+'|'+p.last+'|'+p.name+'|'+t.title}"),'Вилан|Ли|Ли Вилан|т')
    # название клуба и прочие поля не трогаем
    ck('не имя',pg.evaluate("()=>{const o=cleanData({name:'iBilliard',first:'',last:''});return o.name}"),'iBilliard')
    # ввод в турнире
    pg.evaluate("""()=>{S.session='c-1';save=()=>{};const c=club('c-1');c.roster=[];
      const T={id:'cn1',clubId:'c-1',title:'Имена',format:'se',raceTo:2,status:'reg',date:'2026-11-28',players:[],results:{},applications:[]};S.tournaments.push(T);go('t-cn1');UI.tab['cn1']='people';render();CUR={T,b:build(T)}}""")
    pg.wait_for_timeout(300)
    pg.fill('#np-last','жакенов');pg.fill('#np-first','асыл');pg.evaluate("()=>{A.addP()}");pg.wait_for_timeout(400)
    if pg.evaluate("()=>/уже есть в базе/.test((document.getElementById('modal')||{}).textContent||'')"):pg.click('text=Нет, другой человек');pg.wait_for_timeout(300)
    ck('ввод в турнире',pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='cn1');const p=T.players[0]||{};return p.first+'|'+p.last+'|'+p.name}"),'Асыл|Жакенов|Жакенов Асыл')
    ck('в базе клуба',pg.evaluate("()=>{const r=(club('c-1').roster||[])[0]||{};return r.first+'|'+r.last+'|'+r.name}"),'Асыл|Жакенов|Жакенов Асыл')
    ck('на экране',pg.evaluate("()=>/Асыл Жакенов/.test(document.getElementById('app').innerText)"),True)
    ck('создание игрока',pg.evaluate("()=>{const p=mkPlayer('ербол','талгар','','','');return p.name}"),'Талгар Ербол')
    print(('capname ok' if not bad else 'CAPNAME FAIL '+'; '.join(bad)),errs);b.close()
