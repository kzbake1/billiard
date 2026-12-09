# вход клуба: закрытый (неопубликованный) турнир клуба, которого не было в загрузке гостя, появляется в кабинете без обновления страницы (09.12.2026)
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1200)
    # клуб входа в подставной базе
    cid=pg.evaluate("()=>{const u=(__DB.club_admin||[])[0]||{};return u.club_id||((__DB.club||[])[0]||{}).id}")
    pg.evaluate("""cid=>{__DB.tournament.push({id:'priv1',club_id:cid,deleted_at:null,rating:null,data:{title:'ЗАКРЫТЫЙ ТЕСТ',status:'live',format:'se',pub:false,date:'2026-12-07',players:[],results:{}}});S.tournaments=S.tournaments.filter(t=>t.id!=='priv1')}""",cid)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1500)
    pg.evaluate("S.pwOk=true;location.hash='#cabinet';render()");pg.wait_for_timeout(500)
    has=pg.evaluate("()=>[!!S.tournaments.find(t=>t.id==='priv1'&&t.clubId===S.session),document.getElementById('app').innerText.includes('ЗАКРЫТЫЙ ТЕСТ'),S.session]")
    print('login_private','ok' if has[0] and has[1] and not errs else 'FAIL',has,cid,errs)
