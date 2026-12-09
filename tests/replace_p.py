# замена игрока в идущем турнире (09.12.2026): новый игрок встаёт на место того, кто ещё не играл; сыгравшего заменить нельзя
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for vw in [(1280,900),(393,852)]:
        pg=b.new_page(viewport={'width':vw[0],'height':vw[1]});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1000)
        pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1200)
        r=pg.evaluate("""()=>{S.pwOk=true;const c=club(S.session);const P=[...Array(16)].map((_,i)=>mkPlayer('Имя'+i,'Игрок'+i,'',c.city,'',{no:i+1}));
          const T={id:'rpT',clubId:S.session,title:'Замена',format:'de',playoff:'auto',bv:4,po2:1,raceTo:2,status:'live',drawn:true,pub:true,date:'2026-12-09',players:P,results:{}};
          S.tournaments.push(T);const b=build(T);const m=b.all.filter(m=>m.state==='ready');
          T.results[m[0].id]={a:m[0].a.id,b:m[0].b.id,sa:1,sb:0,live:true,done:false,table:1};T.results[m[1].id]={a:m[1].a.id,b:m[1].b.id,sa:0,sb:0,call:true,table:2};
          location.hash='#t-rpT';return {played:m[0].a.id,called:m[1].a.id,free:m[2].a.id,opp:m[2].b.id,m2:m[2].id}}""")
        pg.wait_for_timeout(400);pg.evaluate("UI.tab['rpT']='people';render()");pg.wait_for_timeout(300)
        # сыгравший — кнопки нет
        pg.evaluate(f"A.editP({{dataset:{{id:'{r['played']}'}}}})");pg.wait_for_timeout(200)
        no_btn=pg.evaluate("!document.querySelector('[data-act=repOpen]')");pg.evaluate("closeModal()")
        # вызванный к столу, но не начавший — можно; свободный — можно
        pg.evaluate(f"A.editP({{dataset:{{id:'{r['free']}'}}}})");pg.wait_for_timeout(200)
        pg.click('[data-act=repOpen]');pg.wait_for_timeout(200)
        pg.fill('#rp-first','Бауыржан');pg.fill('#rp-last','Абдукадиров');pg.click('[data-act=repFind]');pg.wait_for_timeout(500)
        if pg.locator('[data-act=pickNew],[data-act=pbNew]').count():pg.locator('[data-act=pickNew],[data-act=pbNew]').first.click();pg.wait_for_timeout(300)
        pg.click('[data-act=repOk]');pg.wait_for_timeout(400)
        res=pg.evaluate(f"""()=>{{const T=S.tournaments.find(t=>t.id==='rpT');const b=build(T);const m=b.all.find(x=>x.id==='{r['m2']}');
          const np=T.players.find(x=>x.last==='Абдукадиров');return {{n:T.players.length,old:T.players.some(x=>x.id==='{r['free']}'),np:!!np,in_m:np&&(m.a.id===np.id||m.b.id===np.id),opp:m.a.id==='{r['opp']}'||m.b.id==='{r['opp']}',no:np&&np.no}}}}""")
        ok=no_btn and res['n']==16 and not res['old'] and res['np'] and res['in_m'] and res['opp'] and not errs
        shot=pg.evaluate("1");print('replace_p','ok' if ok else 'FAIL',vw[0],no_btn,res,errs)
