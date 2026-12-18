# 16.12.2026: «назад» туда, откуда пришли; страница игрока из будущего турнира; прошедшие не начатые — не «Скоро»
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(1200)
    pg.evaluate("""()=>{const c=S.clubs[0];const P=[{id:'u1',name:'Будущий Игрок',first:'Игрок',last:'Будущий'},{id:'u2',name:'Б Б'}];
      S.tournaments.push({id:'rf',title:'Будущий кубок',clubId:c.id,format:'se',status:'reg',players:P,results:{},pub:true,date:kzDay(5)},
        {id:'rp',title:'Прошлый несостоявшийся',clubId:c.id,format:'se',status:'reg',players:[],results:{},pub:true,date:kzDay(-5)});render()}""")
    R={}
    def go(h):
        pg.evaluate("h=>{location.hash=h}",h);pg.wait_for_timeout(250)
    go('#clubs');R['cardsPast']=pg.evaluate("()=>document.getElementById('app').innerText.includes('Прошлый несостоявшийся')")
    cid=pg.evaluate("()=>S.clubs[0].id")
    go('#c-'+cid);t=pg.evaluate("()=>document.getElementById('app').innerText")
    R['clubGone']='Не состоялись' in t and 'Прошлый несостоявшийся' in t
    go('#t-rf');R['tBack']=pg.evaluate("()=>[document.querySelector('.tb-top .z-bk').getAttribute('href'),document.querySelector('.tb-top .z-bk').innerText.trim()]")
    go('#p-u1');t=pg.evaluate("()=>document.getElementById('app').innerText");R['pPage']=['Ближайшие турниры' in t,'Будущий кубок' in t,'не найден' in t]
    R['pBack']=pg.evaluate("()=>document.querySelector('.z-bk').getAttribute('href')")
    go('#home');go('#t-rf');R['tBackHome']=pg.evaluate("()=>document.querySelector('.tb-top .z-bk').getAttribute('href')")
    ok=(not R['cardsPast'] and R['clubGone'] and R['tBack'][0]=='#c-'+cid and R['pPage']==[True,True,False] and R['pBack']=='#t-rf' and R['tBackHome']=='#home' and not errs)
    print('audit2','ok' if ok else 'FAIL',R,errs)
