# 16.12.2026: клуб не меняет имя игрока, у которого есть сыгранные встречи (кроме регистра букв; первая буква всегда заглавная); у новичка — меняет
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1200)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1500)
    r=pg.evaluate("""()=>{const c=club(S.session);c.roster=c.roster||[];
      const P1={id:'nl1',first:'Арман',last:'Алиев',name:'Алиев Арман'},B={id:'nl2',first:'Бек',last:'Беков',name:'Беков Бек'},N={id:'nl3',first:'Нов',last:'Новиков',name:'Новиков Нов'};c.roster.push(P1,B,N);
      const T={id:'nlT',title:'T',clubId:S.session,format:'se',status:'live',players:[P1,B].map(x=>Object.assign({},x)),results:{},pub:true,date:'2026-12-10'};
      const m=build(T).all.find(x=>x.state==='ready');T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true};S.tournaments.push(T);
      const tryR=(id,first)=>{A.rEdit({dataset:{id}});document.getElementById('re-first').value=first;A.rSave({dataset:{id}});const e=document.getElementById('re-err');const msg=e?e.textContent:'';closeModal();return msg};
      const m1=tryR('nl1','Другой'),f1=P1.first,m2=tryR('nl1','арМан'),m3=tryR('nl3','Новое');
      return [m1.includes('уже играл'),f1,m2,P1.first,m3,N.first]}""")
    ok=r[0] and r[1]=='Арман' and r[2]=='' and r[3]=='АрМан' and r[4]=='' and r[5]=='Новое' and not errs
    print('name_lock','ok' if ok else 'FAIL '+str(r)+' '+str(errs))
