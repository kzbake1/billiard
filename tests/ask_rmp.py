# Крестик у игрока (и «Удалить» в карточке): сайт переспрашивает, «Отмена» никого не трогает. Ожидается «ask_rmp ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""()=>{S.session='c-1';window.__saved=0;save=()=>{window.__saved++};
  const P=Array.from({length:4},(_,i)=>({id:'r'+i,first:'Игрок',last:'Номер'+(i+1),name:'Номер'+(i+1)+' Игрок'}));
  S.tournaments=S.tournaments.filter(t=>t.id!=='rp1');
  S.tournaments.push({id:'rp1',clubId:'c-1',title:'Крестик',format:'de',playoff:4,raceTo:2,status:'reg',pub:true,date:'2026-12-20',players:P,results:{},applications:[]});
  location.hash='#t-rp1';UI.tab['rp1']='players';render()}"""
N="()=>S.tournaments.find(t=>t.id==='rp1').players.map(p=>p.id).join()"
OPEN="()=>document.getElementById('modal').classList.contains('open')"
TXT="()=>document.getElementById('modal').textContent"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'));bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    for vw,vh,mob in ((1280,900,False),(390,844,True)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900);pg.evaluate(SET);pg.wait_for_timeout(300)
        X='table.tb [data-act=askRmP][data-id=r1]'
        pg.click(X);pg.wait_for_timeout(200)
        ck(t+'спрашивает и называет игрока',pg.evaluate(OPEN) and 'Убрать игрока?' in pg.evaluate(TXT) and 'Номер2' in pg.evaluate(TXT),pg.evaluate(TXT))
        ck(t+'до ответа никто не удалён',pg.evaluate(N)=='r0,r1,r2,r3' and pg.evaluate('()=>__saved')==0)
        if os.environ.get('SHOT'):pg.screenshot(path=f"{os.environ['SHOT']}/ask_{vw}.png")
        pg.click('#modal .pm-acts [data-act=close]');pg.wait_for_timeout(200)
        ck(t+'«Отмена» оставляет игрока',pg.evaluate(N)=='r0,r1,r2,r3' and not pg.evaluate(OPEN))
        pg.click(X);pg.wait_for_timeout(200);pg.click('#modal [data-act=rmP]');pg.wait_for_timeout(300)
        ck(t+'«Да, убрать» убирает только его и сохраняет',pg.evaluate(N)=='r0,r2,r3' and not pg.evaluate(OPEN) and pg.evaluate('()=>__saved')>=1,pg.evaluate(N))
        pg.click('tr.ped[data-id=r2] b');pg.wait_for_timeout(250);pg.click('#modal [data-act=askRmP]');pg.wait_for_timeout(200)
        ck(t+'из карточки тоже спрашивает','Номер3' in pg.evaluate(TXT) and pg.evaluate(N)=='r0,r2,r3')
        pg.click('#modal [data-act=rmP]');pg.wait_for_timeout(300);ck(t+'из карточки убирает',pg.evaluate(N)=='r0,r3',pg.evaluate(N))
        w=pg.evaluate("()=>[1,3,5,11,21,22,27].map(n=>n+' матч'+pluralM(n)).join()");ck(t+'матчей',w=='1 матч,3 матча,5 матчей,11 матчей,21 матч,22 матча,27 матчей',w)
        pg.context.close()
    print(('ask_rmp ok' if not bad else 'ASK_RMP FAIL '+'; '.join(bad)),errs);b.close()
