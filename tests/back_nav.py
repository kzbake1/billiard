# «Назад» с /t/<id> на главную: страница должна смениться (Chrome шлёт только popstate). Ожидается «back ok» и [].
from playwright.sync_api import sync_playwright
mock=open('/home/claude/site/tests/mock.js').read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_context(viewport={'width':1200,'height':800}).new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://127.0.0.1:8765/#home');pg.wait_for_timeout(1200)
    pg.evaluate("""()=>{const T={id:'abc1',clubId:'c-1',title:'Турнир Х',format:'se',raceTo:2,status:'live',date:'2026-11-28',players:[],results:{},applications:[],pub:true};S.tournaments.push(T);render()}""")
    pg.wait_for_timeout(300);pg.click('a[href="#t-abc1"]');pg.wait_for_timeout(500)
    a=pg.evaluate("location.pathname+'|'+(document.querySelector('h1')||{}).textContent")
    pg.go_back();pg.wait_for_timeout(600)
    b2=pg.evaluate("location.pathname+location.hash+'|'+(document.querySelector('h1')||{}).textContent")
    pg.go_forward();pg.wait_for_timeout(600)
    c=pg.evaluate("location.pathname+'|'+(document.querySelector('h1')||{}).textContent")
    s=f'{a} || {b2} || {c}'
    print(('back ok ' if 'Турнир Х' in a and 'Бильярдные' in b2 and 'Турнир Х' in c else 'BACK FAIL ')+s,errs)
