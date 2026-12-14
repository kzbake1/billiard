# регистрация финала: в «Вышедшие из отбора» нет старых отборов (старше 3 дней) и отборов, чьи вышедшие уже в другом турнире (14.12.2026)
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(1000)
    r=pg.evaluate("""()=>{const d=n=>new Date(Date.now()+5*36e5-n*864e5).toISOString().slice(0,10);const cid='cq';S.clubs.push({id:cid,name:'К'});
      const P=k=>[...Array(8)].map((_,i)=>({id:k+i,name:k+i,no:i+1}));
      stQuals=t=>t._q||[];const mkQ=(id,title,date)=>{const pl=P(id);return {id,title,date,clubId:cid,format:'de',stopAt:4,status:'live',players:pl,results:{},_q:pl.slice(0,4)}};
      const q1=mkQ('qa','СВЕЖИЙ',d(1)),q4=mkQ('qd','ПОВТОР',d(0)),q2=mkQ('qb','СТАРЫЙ',d(6)),q3=mkQ('qc','ИСПОЛЬЗОВАН',d(0));
      S.tournaments.push(q1,q2,q3,q4);q4._q=q4.players.slice(0,4);const used=stQuals(q3);S.tournaments.push({id:'fin0',clubId:cid,title:'Финал вчера',date:d(0),status:'live',format:'se',players:used.map((p,i)=>({id:p.id,name:p.name,no:i+1})),results:{}});
      S.tournaments.push({id:'fin00',clubId:cid,title:'Финал позавчера',date:d(2),status:'done',format:'se',players:q4._q.map((p,i)=>({id:p.id,name:p.name,no:i+1})),results:{}});
      const F={id:'fin1',clubId:cid,title:'Новый финал',date:d(0),status:'reg',format:'se',players:[],results:{}};S.tournaments.push(F);
      return {q1:stQuals(q1).length,list:qSrc(F).map(t=>t.title).join(',')}}""")
    ok=sorted(r['list'].split(','))==['ПОВТОР','СВЕЖИЙ'] and not errs
    print('qsrc','ok' if ok else 'FAIL',r,errs)
