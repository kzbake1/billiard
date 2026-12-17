# 16.12.2026: главная — цифры и ближайший турнир в синем блоке, «Сейчас турниров нет», у отбора «вышли N», реклама под списками
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1440,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(1200)
    r=pg.evaluate("""()=>{const c=S.clubs[0];const P=[...Array(16)].map((_,i)=>({id:'h'+i,name:'Игрок '+i}));
      const Q={id:'q1',title:'Отбор',clubId:c.id,city:'Алматы',discipline:'Московская пирамида',format:'de',status:'live',players:P,results:{},pub:true,date:kzDay(-1),stopAt:4};
      for(let i=0;i<80;i++){const mm=build(Q).all.find(x=>x.state==='ready');if(!mm)break;Q.results[mm.id]={a:mm.a.id,b:mm.b.id,sa:2,sb:0,done:true}}
      S.tournaments.length=0;S.tournaments.push(Q);render();const app=document.getElementById('app');
      const side=app.querySelector('.hhero.k3');const none=app.querySelector('.h-none');
      return [build(Q).finished,!!(build(Q).stop||Q.stopAt),side&&!app.querySelector('.hh-nx')&&!app.innerText.includes('Пока не объявлен')&&!!document.querySelector('#hnav a.on'),!!none,app.innerText.includes('вышли 4'),getComputedStyle(side).display]}""")
    ok=r[0] and r[1] and r[2] and not r[3] and r[4] and r[5]=='block' and not errs
    print('home_ux','ok' if ok else 'FAIL '+str(r)+' '+str(errs))
