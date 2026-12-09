# главная: идущий турнир другого клуба, у которого живое обновление потерялось, подтягивается сверкой раз в 15 с (08.12.2026)
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('file:///home/claude/site_t/index.html#home');pg.wait_for_timeout(1500)
    r=pg.evaluate("""async()=>{const d={title:'старое',format:'se',status:'live',players:[{id:'a1',name:'А'},{id:'a2',name:'Б'}],results:{},pub:true,date:'2026-12-08'};
      S.tournaments.push(Object.assign({},d,{id:'zz1',clubId:'other'}));__DB.tournament.push({id:'zz1',club_id:'other',deleted_at:null,rating:null,data:Object.assign({},d,{title:'ОБНОВЛЕНО',_r:5})});
      RS_AT=0;await resyncT();await new Promise(r=>setTimeout(r,300));return (S.tournaments.find(x=>x.id==='zz1')||{}).title}""")
    print('resync', 'ok' if r=='ОБНОВЛЕНО' and not errs else 'FAIL '+str(r)+' '+str(errs))
