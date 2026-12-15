# 15.12.2026: доигранные турниры клуба не перекачиваются каждые 15 с; идущие и свежий отбор с остановкой — перекачиваются
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1200)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1500)
    r=pg.evaluate("""async()=>{const cid=S.session;const P=[{id:'s1',name:'А'},{id:'s2',name:'Б'}];
      const mk=(id,extra)=>Object.assign({id,title:id,clubId:cid,format:'se',status:'live',players:P,results:{},pub:true,date:kzDay(0)},extra||{});
      const F=mk('fin1'),L=mk('liv1'),Q=mk('q1',{stopAt:4}),Qo=mk('q2',{stopAt:4,date:kzDay(-10)});
      [F,Q,Qo].forEach(t=>{const m=build(t).all.find(x=>x.state==='ready');t.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true}});
      S.tournaments.push(F,L,Q,Qo);
      const seen=[];const of=sb.from.bind(sb);sb.from=n=>{const q=of(n);const oi=q.select.bind(q);q.select=c=>{const x=oi(c);const oin=x.in.bind(x);x.in=(k,v)=>{seen.push(...v);return oin(k,v)};return x};return q};
      RS_AT=0;CUR=null;await resyncT();sb.from=of;
      return [tFin(F),tFin(L),seen.includes('fin1'),seen.includes('liv1'),seen.includes('q1'),seen.includes('q2')]}""")
    ok=r==[True,False,False,True,True,False] and not errs
    print('sync_fin','ok' if ok else 'FAIL '+str(r)+' '+str(errs))
