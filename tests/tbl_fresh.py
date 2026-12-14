# 14.12.2026: вызов на стол сверяется с базой — стол, занятый другим турниром клуба с другого устройства, не выдаётся
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('file:///home/claude/site_t/index.html#home');pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{const cid=S.clubs[0].id;const mk=(id,t)=>({id,title:t,format:'se',status:'live',players:[{id:id+'a',name:'А'},{id:id+'b',name:'Б'},{id:id+'c',name:'В'},{id:id+'d',name:'Г'}],results:{},pub:true,date:'2026-12-14',clubId:cid,_r:1});
      const A1=mk('ta1','Турнир один'),B1=mk('tb1','Турнир два');S.tournaments.push(A1,B1);
      const row=t=>({id:t.id,club_id:cid,deleted_at:null,rating:null,data:JSON.parse(JSON.stringify(t))});__DB.tournament.push(row(A1),row(B1));location.hash='#t-ta1'}""")
    pg.wait_for_timeout(800)
    r=pg.evaluate("""async()=>{const d=__DB.tournament.find(x=>x.id==='tb1').data;const m0=CUR.b.all.find(m=>m.state==='ready');
      // на «другом устройстве» турнир два занял стол 1 — у нас об этом ещё не знают
      const mb=build(S.tournaments.find(t=>t.id==='tb1')).all.find(m=>m.state==='ready');d.results[mb.id]={a:mb.a.id,b:mb.b.id,sa:0,sb:0,live:true,done:false,table:1,ts:1,start:1};d._r=2;
      const before=busyTables(CUR.T.clubId).has(1);A.callT({dataset:{mid:m0.id,t:'1'}});await new Promise(r=>setTimeout(r,500));
      const t1=CUR.T.results[m0.id];const msg=(document.getElementById('toast')||{}).textContent||'';
      A.callT({dataset:{mid:m0.id,t:'2'}});await new Promise(r=>setTimeout(r,500));const t2=CUR.T.results[m0.id];
      return [before,!!t1,msg,t2&&t2.table]}""")
    ok=r[0] is False and r[1] is False and 'Турнир два' in r[2] and r[3]==2 and not errs
    print('tbl_fresh', 'ok' if ok else 'FAIL '+str(r)+' '+str(errs))
