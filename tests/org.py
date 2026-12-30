# 15.12.2026: аккаунт «Организатор» (kind='org'): город/место/столы у турнира, не в списке клубов, турнир виден у клуба-площадки, столы разных турниров не мешают друг другу
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1300,'height':1000});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1200)
    pg.evaluate("""()=>{const o=S.clubs.find(c=>c.id==='c-1');o.kind='org';o.name='Pro Billiards Kazakhstan';__DB.club[0].kind='org';
      const v={id:'c-9',name:'Клуб Шымкент',city:'Шымкент',tables:20,address:'ул. Тауке хана 1',floors:[],roster:[]};S.clubs.push(v);__DB.club.push(Object.assign({deleted_at:null,kind:'club'},v))}""")
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1500)
    pg.evaluate("S.pwOk=true;S.clubs.find(c=>c.id==='c-1').kind='org';location.hash='#create';render()");pg.wait_for_timeout(500)
    pg.screenshot(path='/tmp/org_create.png',full_page=True)
    R={}
    R['form']=pg.evaluate("()=>!!document.getElementById('w-tables')&&!!document.getElementById('w-venue')")
    pg.fill('[data-w=title]','Кубок Pro Billiards');pg.select_option('#w-city','Алматы');pg.fill('#w-tables','6');pg.fill('#w-venue','Клуб Шымкент')
    pg.dispatch_event('#w-venue','input');pg.fill('[data-w=clubPhone]','+7 700 111 22 33');pg.fill('[data-w=race]','4');pg.click('[data-act=wSave]');pg.wait_for_timeout(600)
    R['T']=pg.evaluate("()=>{const T=S.tournaments.find(t=>t.title==='Кубок Pro Billiards');return T?[T.city,T.tables,T.venueId,T.venue]:null}")
    # второй турнир — в другом городе, своё место
    pg.evaluate("""()=>{const T=S.tournaments.find(t=>t.title==='Кубок Pro Billiards');const P=[...Array(4)].map((_,i)=>({id:'q'+i,name:'И'+i}));
      const T2={id:'o2',title:'Кубок Астаны',clubId:'c-1',city:'Астана',tables:4,venue:'Зал «Арена»',venueId:'',format:'se',status:'live',players:P,results:{},pub:true,date:T.date};S.tournaments.push(T2);
      Object.assign(T,{players:P.map(p=>Object.assign({},p,{id:p.id+'x'})),status:'live',format:'se',results:{}});
      const m1=build(T).all.find(m=>m.state==='ready'),m2=build(T2).all.find(m=>m.state==='ready');
      T2.results[m2.id]={a:m2.a.id,b:m2.b.id,sa:0,sb:0,live:true,done:false,table:1,ts:1,start:1};save()}""")
    R['busy']=pg.evaluate("()=>{const T=S.tournaments.find(t=>t.title==='Кубок Pro Billiards'),T2=tById('o2');return [busyTables(T).has(1),busyTables(T2).has(1),tc(T).tables,tc(T2).tables,hasFree(T)]}")
    R['clubs']=pg.evaluate("()=>{location.hash='#clubs';render();return document.getElementById('app').innerText.includes('Pro Billiards')}")
    pg.wait_for_timeout(200)
    R['venue']=pg.evaluate("()=>{location.hash='#c-c-9';render();return document.getElementById('app').innerText.includes('Кубок Pro Billiards')}")
    pg.wait_for_timeout(200)
    R['orgpage']=pg.evaluate("()=>{location.hash='#c-c-1';render();const t=document.getElementById('app').innerText.toLowerCase();return [t.includes('организатор турниров'),t.includes('кубок астаны')]}")
    pg.wait_for_timeout(200)
    R['hero']=pg.evaluate("()=>{const T=S.tournaments.find(t=>t.title==='Кубок Pro Billiards');location.hash='#t-'+T.id;render();const t=document.querySelector('.tb-g .z-meta').innerText;return [t.includes('Клуб Шымкент'),t.includes('Организатор'),t.includes('Шымкент')]}")
    pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/org_hero.png')
    R['tablesTab']=pg.evaluate("()=>{UI.tab[CUR.T.id]='tables';render();return document.querySelectorAll('.tcard').length}")
    R['cab']=pg.evaluate("()=>{location.hash='#cabinet';UI.cabTab='i';render();const t=document.getElementById('app').innerText;return [t.includes('Залы и столы'),t.includes('Об организаторе')]}")
    ok=(R['form'] and R['T']==['Шымкент',6,'c-9','Клуб Шымкент'] and R['busy']==[False,True,6,4,True] and not R['clubs'] and R['venue'] and R['orgpage']==[True,True]
        and R['hero']==[True,True,True] and R['tablesTab']==6 and R['cab']==[False,True] and not errs)
    print('org','ok' if ok else 'FAIL',R,errs)
