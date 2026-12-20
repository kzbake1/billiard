# 16.12.2026: клуб не меняет имя игрока, у которого есть сыгранные встречи (кроме регистра букв; первая буква всегда заглавная); у новичка — меняет
# 20.12.2026: если игрока в базу добавил этот же клуб — имя менять можно и после сыгранных встреч; запрет остаётся для карточек другого клуба и без автора
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1200)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1500)
    r=pg.evaluate("""()=>{const c=club(S.session);c.roster=c.roster||[];const me=S.session;
      // nl1 — карточка без автора (старая), nl4 — чужого клуба, nl5 — своя; все трое уже играли. nl3 — новичок без автора.
      const P1={id:'nl1',first:'Арман',last:'Алиев',name:'Алиев Арман'},B={id:'nl2',first:'Бек',last:'Беков',name:'Беков Бек'},N={id:'nl3',first:'Нов',last:'Новиков',name:'Новиков Нов'},
            O={id:'nl4',first:'Чужой',last:'Чужов',name:'Чужов Чужой',_by:'c-other'},M={id:'nl5',first:'Едуард',last:'Пак',name:'Пак Едуард',_by:me};c.roster.push(P1,B,N,O,M);
      const T={id:'nlT',title:'T',clubId:me,format:'se',status:'live',players:[P1,B,O,M].map(x=>Object.assign({},x)),results:{},pub:true,date:'2026-12-10'};
      build(T).all.filter(x=>x.state==='ready').forEach(m=>{T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true}});S.tournaments.push(T);
      const played=['nl1','nl4','nl5'].map(pHasPlayed);
      const tryR=(id,first)=>{A.rEdit({dataset:{id}});document.getElementById('re-first').value=first;A.rSave({dataset:{id}});const e=document.getElementById('re-err');const msg=e?e.textContent:'';closeModal();return msg};
      const m1=tryR('nl1','Другой'),f1=P1.first,m2=tryR('nl1','арМан'),m3=tryR('nl3','Новое');
      const m4=tryR('nl4','Свой'),f4=O.first,m5=tryR('nl5','Эдуард'),f5=M.first;
      // то же правило в окне участника турнира
      location.hash='#t-nlT';render();if(!CUR||CUR.T!==T)CUR={T};const tryP=(id,first)=>{A.editP({dataset:{id}});document.getElementById('ep-first').value=first;A.saveP({dataset:{id}});const e=document.getElementById('ep-err');const msg=e?e.textContent:'';closeModal();return msg};
      const t4=tryP('nl4','Свой'),tf4=T.players.find(x=>x.id==='nl4').first,t5=tryP('nl5','Эдик'),tf5=T.players.find(x=>x.id==='nl5').first,rf5=M.first;
      // игрок, созданный в этой сессии, — свой
      const np=mkPlayer('Новый','Игроков','','','');
      return {old:[m1.includes('уже играл'),f1,m2,P1.first,m3,N.first],played,other:[m4.includes('другой клуб')&&m4.includes('+7 776 430 83 22'),f4],mine:[m5,f5],inT:[t4.includes('другой клуб'),tf4,t5,tf5,rf5],fresh:[pMine(np.id),pMine('nl4'),pMine('nl5'),pMine('nl1')]}}""")
    o=r['old']
    ok=(o[0] and o[1]=='Арман' and o[2]=='' and o[3]=='АрМан' and o[4]=='' and o[5]=='Новое'
        and r['played']==[True,True,True]
        and r['other']==[True,'Чужой'] and r['mine']==['','Эдуард']
        and r['inT']==[True,'Чужой','','Эдик','Эдик'] and r['fresh']==[True,False,True,False] and not errs)
    print('name_lock','ok' if ok else 'FAIL '+str(r)+' '+str(errs))
