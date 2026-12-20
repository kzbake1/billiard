# Админка, игроки: кнопка «Это разные люди» убирает пару тёзок из «Возможных дублей», записи остаются отдельными. Ожидается «pl_diff ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_context(viewport={'width':1280,'height':900}).new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.route('**/functions/v1/admin',lambda r:r.fulfill(body='{"clubs":[{"id":"c-1","name":"БК «Пирамида»","city":"Алматы","email":"club@x.kz","created_at":"2026-11-20T10:00:00Z","tables":8}]}',content_type='application/json'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(900)
    pg.evaluate("""()=>{const P=(id,first,last,x)=>({id,merged_into:null,created_by:null,data:Object.assign({id,first,last,name:last+' '+first,city:'',rank:'б/р',birth:''},x||{})});
      __DB.player.push(P('m1','Михаил','Ли',{rank:'МС',birth:'1990',city:'Алматы'}),P('m2','Михаил','Ли'),P('i1','Иван','Иванов'),P('i2','Иван','Иванов',{city:'Семей'}))}""")
    pg.fill('#lg-email','admin@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1300)
    pg.evaluate("location.hash='#admin/players'");pg.wait_for_timeout(500)
    bad=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    G="()=>[...document.querySelectorAll('.apl-g')].map(g=>(g.querySelector('[data-act=adPlDiff]')||{dataset:{}}).dataset.ids||'')"
    g0=pg.evaluate(G);ck('обе пары тёзок показаны как возможные дубли','m1,m2' in g0 and 'i1,i2' in g0,g0)
    pg.click('[data-act=adPlDiff][data-ids="m1,m2"]');pg.wait_for_timeout(300)
    ck('окно спрашивает подтверждение',pg.evaluate("()=>/Это разные люди\\?/.test(document.getElementById('modal').textContent)&&/Михаил Ли/.test(document.getElementById('modal').textContent)"))
    pg.click('[data-act=adPlDiffDo]');pg.wait_for_timeout(500)
    g1=pg.evaluate(G);ck('пара исчезла из дублей, другая осталась','m1,m2' not in g1 and 'i1,i2' in g1 and len(g1)==len(g0)-1,g1)
    ck('в базу записана пара',pg.evaluate("()=>__DB.player_distinct.length===1&&__DB.player_distinct[0].a==='m1'&&__DB.player_distinct[0].b==='m2'"))
    ck('обе записи на месте, не объединены',pg.evaluate("()=>['m1','m2'].every(id=>AD.players.some(p=>p.id===id))&&__DB.player.filter(r=>r.merged_into).length===0"))
    ck('обе видны в списке «Все игроки»',pg.evaluate("()=>(document.querySelector('.apl-tb').innerText.match(/Михаил Ли/g)||[]).length===2"))
    # после повторной загрузки отметка сохраняется
    pg.evaluate("async()=>{AD.nd=new Set();AD.nd=await loadND();render()}");pg.wait_for_timeout(300)
    ck('после перезагрузки пара по-прежнему скрыта','m1,m2' not in pg.evaluate(G))
    # появился третий тёзка — группа показывается снова, уже из трёх
    pg.evaluate("()=>{AD.players.push({id:'m3',first:'Михаил',last:'Ли',name:'Ли Михаил',city:'',rank:'б/р',birth:'',_by:''});render()}");pg.wait_for_timeout(300)
    ck('третий тёзка снова показывает группу',any(x=='m1,m2,m3' for x in pg.evaluate(G)),pg.evaluate(G))
    # объединение вручную остаётся доступным
    ck('кнопка «Оставить эту запись» у других пар на месте',pg.evaluate("()=>document.querySelectorAll('[data-act=adPlKeep]').length>=2"))
    print(('pl_diff ok' if not bad else 'PL_DIFF FAIL '+'; '.join(bad)),errs);b.close()
