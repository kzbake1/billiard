# 17.12.2026: в финале — ссылки на отборы, из которых вышли игроки; в отборе — ссылка на финал
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(1200)
    r=pg.evaluate("""()=>{const c=S.clubs[0];const mkP=p=>[...Array(16)].map((_,i)=>({id:p+i,name:p+' '+i}));
      const mkQ=(id,t,pp)=>{const Q={id,title:t,clubId:c.id,city:'Алматы',format:'de',bv:4,drawn:true,po2:1,playoff:'auto',raceTo:2,seedMode:'list',status:'live',players:pp,results:{},pub:true,date:kzDay(-1),stopAt:4};for(let i=0;i<80;i++){const m=build(Q).all.find(x=>x.state==='ready');if(!m)break;Q.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true}}return Q};
      const A=mkQ('qa','Отбор крепкие',mkP('a')),B=mkQ('qb','Отбор сладкие',mkP('b'));S.tournaments.push(A,B);
      const fp=[...stQuals(A),...stQuals(B)].map(p=>Object.assign({},p));
      const F={id:'fin',title:'Финал',clubId:c.id,city:'Алматы',format:'se',status:'live',players:fp,results:{},pub:true,date:kzDay(0)};S.tournaments.push(F);
      for(let i=0;i<10;i++){const m=build(F).all.find(x=>x.state==='ready');if(!m)break;F.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true}}
      location.hash='#t-fin';UI.tab=UI.tab||{};UI.tab['fin']='result';render();const t1=(document.querySelector('.rs-g>section+section')||{innerText:''}).innerText+(document.querySelector('.tb-g .z-meta').innerText.includes('Отборы:')?' HERO':'');
      window.__t1=1;location.hash='#t-qa';render();const t2=document.querySelector('.tb-g .z-meta').innerText;
      return [stQuals(A).length,t1.includes('Отбор крепкие')&&t1.includes('Отбор сладкие')&&t1.includes('Сетка отбора')&&!t1.includes('HERO'),t2.includes('Финал: Финал')]}""")
    pg.evaluate("()=>{location.hash='#t-fin';render()}");pg.wait_for_timeout(300);pg.screenshot(path='/tmp/ql.png',full_page=True)
    ok=r[0]==4 and r[1] and r[2] and not errs
    print('qlinks','ok' if ok else 'FAIL '+str(r)+' '+str(errs))
