# фото игрока: загрузка в карточке участника → фото в профиле; удаление
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1280,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(900)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1200)
    pg.evaluate("""(()=>{S.pwOk=true;const T={id:'ph1',clubId:S.session,title:'Фото',discipline:'Московская пирамида',format:'de',playoff:'auto',po2:1,bv:2,raceTo:2,status:'live',drawn:true,date:'2026-12-01',pub:true,players:Array.from({length:8},(_,i)=>({id:'f'+i,first:'Имя'+i,last:'Фам'+i,name:'Фам'+i+' Имя'+i,no:i+1})),results:{}};simulate(T,999);S.tournaments.push(T);location.hash='#t-ph1'})()""");pg.wait_for_timeout(700)
    pg.evaluate("UI.tab[CUR.T.id]='people';render()");pg.wait_for_timeout(300)
    pg.evaluate("A.editP({dataset:{id:'f0'}})");pg.wait_for_timeout(300)
    assert pg.locator('[data-pphoto="f0"]').count()==1,'no photo input'
    pg.set_input_files('[data-pphoto="f0"]',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'face.jpg'));pg.wait_for_timeout(1500)
    up=pg.evaluate("window.__up");ph=pg.evaluate("CUR.T.players.find(p=>p.id==='f0').photo")
    ok1=up and up[0]=='player-photo' and up[1]=='f0/photo.webp' and up[2]<290000 and 'player-photo/f0/photo.webp?v=' in ph
    pg.evaluate("closeModal();location.hash='#p-f0'");pg.wait_for_timeout(600)
    ok2=pg.evaluate("!!document.querySelector('.z-ph .av img')")
    pg.evaluate("location.hash='#t-ph1'");pg.wait_for_timeout(500);pg.evaluate("A.editP({dataset:{id:'f0'}})");pg.wait_for_timeout(300)
    pg.click('[data-act="pPhotoDel"]');pg.wait_for_timeout(700)
    ok3=pg.evaluate("window.__rm&&window.__rm[0]==='f0/photo.webp'&&!CUR.T.players.find(p=>p.id==='f0').photo")
    # подмена: чужая ссылка в фото отбрасывается
    ok4=pg.evaluate("cleanData({photo:'https://evil.com/x.webp'},'x').photo===''&&cleanData({photo:'https://dhsrklircobualygdacz.supabase.co/storage/v1/object/public/player-photo/f0/photo.webp?v=1'},'x').photo!==''")
    print('pphoto', 'ok' if ok1 and ok2 and ok3 and ok4 else 'FAIL', ok1,ok2,ok3,ok4,up and up[2],errs)
    b.close()
