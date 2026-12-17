# 17.12.2026: встреча закрывается сама при победном счёте; зависшая запись — красная плашка «нет связи», потом — предложение обновить
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1200)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1500)
    pg.set_default_timeout(90000)
    r=pg.evaluate("""async()=>{const P=[{id:'h1',name:'А А'},{id:'h2',name:'Б Б'}];const T={id:'hT',title:'T',clubId:S.session,format:'se',status:'live',players:P,results:{},pub:true,date:kzDay(0),raceTo:2};S.tournaments.push(T);
      location.hash='#t-hT';render();const m=CUR.b.all.find(x=>x.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,sa:0,sb:0,live:true,done:false,table:1,ts:1,start:1};CUR={T,b:build(T)};
      A.sc({dataset:{mid:m.id,side:'b',d:1}});const d1=T.results[m.id].done;A.sc({dataset:{mid:m.id,side:'b',d:1}});const d2=T.results[m.id].done;const undo=!!UI.undo;
      save();await saveQ;await new Promise(z=>setTimeout(z,300));// зависание записи (турнир уже в базе)
      const of=sb.from.bind(sb);sb.from=n=>{const q=of(n);if(n==='tournament'){q.select=()=>({eq:()=>({maybeSingle:()=>new Promise(()=>{})})})}return q};
      const cls=()=>(document.getElementById('svst')||{}).className||'';const wait=async(k)=>{for(let i=0;i<60;i++){if(cls().includes(k))return cls();await new Promise(z=>setTimeout(z,500))}return cls()};T.title='T2';save();const s1=await wait('fail');
      T.title='T3';save();const s2=await wait('hang');sb.from=of;
      return [d1,d2,undo,s1,s2]}""")
    ok=r[0] is False and r[1] is True and r[2] and 'fail' in r[3] and 'hang' in r[4] and not errs
    print('save_hang','ok' if ok else 'FAIL '+str(r)+' '+str(errs))
