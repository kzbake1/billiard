# «Отменить сетку»: пока ни одна встреча не начата, клуб возвращает турнир в подготовку; после начала — нельзя. Ожидается «unbuild ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""()=>{S.session='c-1';window.__saved=0;save=()=>{window.__saved++};
  const P=Array.from({length:8},(_,i)=>({id:'u'+i,first:'Игрок',last:'Номер'+(i+1),name:'Номер'+(i+1)+' Игрок',no:i+1,seed:false}));
  S.tournaments=S.tournaments.filter(t=>t.id!=='ub1');
  S.tournaments.push({id:'ub1',clubId:'c-1',title:'Отмена сетки',format:'de',playoff:4,third:false,raceTo:2,status:'live',drawn:true,pub:true,date:'2026-12-20',players:P,results:{},applications:[]});
  location.hash='#t-ub1';UI.tab['ub1']='grid';UI.tmenu=null;render()}"""
SIG="()=>{const T=S.tournaments.find(t=>t.id==='ub1');return build(T).all.map(m=>[m.id,m.a&&m.a.id,m.b&&m.b.id].join(':')).join('|')}"
T="()=>{const T=S.tournaments.find(t=>t.id==='ub1');return {st:T.status,res:Object.keys(T.results||{}).length,n:T.players.length,nos:T.players.map(p=>p.no).join(','),drawn:T.drawn,saved:window.__saved}}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    for vw,vh,mob in ((1280,900,False),(390,844,True)):
        t=f'{vw}: ';pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900)
        pg.evaluate(SET);pg.wait_for_timeout(300);sig0=pg.evaluate(SIG)
        pg.click('[data-act=tmenu]');pg.wait_for_timeout(250)
        ck(t+'в меню есть «Отменить сетку»',pg.evaluate("()=>{const e=document.querySelector('[data-act=askUnbuild]');if(!e)return false;const r=e.getBoundingClientRect();return /Отменить сетку/.test(e.textContent)&&r.width>0&&r.left>=0&&r.right<=innerWidth}"))
        pg.click('[data-act=askUnbuild]');pg.wait_for_timeout(250)
        ck(t+'сайт переспрашивает',pg.evaluate("()=>/Отменить сетку\\?/.test(document.getElementById('modal').textContent)"))
        ck(t+'до подтверждения ничего не меняется',pg.evaluate(T)['st']=='live')
        pg.click('[data-act=unbuildT]');pg.wait_for_timeout(350);r=pg.evaluate(T)
        ck(t+'турнир вернулся в подготовку',r['st']=='reg' and r['res']==0,r)
        ck(t+'участники и номера на месте',r['n']==8 and r['nos']=='1,2,3,4,5,6,7,8' and r['drawn'] is True,r)
        ck(t+'изменение сохранено',r['saved']>=1,r)
        ck(t+'открыта подготовка, пункта «Отменить сетку» больше нет',pg.evaluate("()=>/Жеребь/.test(document.getElementById('app').innerText)")and not pg.evaluate("()=>{UI.tmenu='ub1';render();return !!document.querySelector('[data-act=askUnbuild]')}"))
        # сетку можно построить заново — она та же
        pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ub1');UI.tmenu=null;T.status='live';T.results={};UI.tab['ub1']='grid';render()}");pg.wait_for_timeout(200)
        ck(t+'заново построенная сетка совпадает с прежней',pg.evaluate(SIG)==sig0)
        # встреча поставлена на стол — отменять нельзя
        pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ub1');const m=build(T).all.find(m=>m.a&&m.b);T.results[m.id]={a:m.a.id,b:m.b.id,sa:0,sb:0,live:true,done:false,table:1,ts:1,start:1};UI.tmenu='ub1';render()}");pg.wait_for_timeout(200)
        ck(t+'после начала встречи пункта в меню нет',pg.evaluate("()=>!document.querySelector('[data-act=askUnbuild]')&&!!document.querySelector('[data-act=askDel]')"))
        pg.evaluate("()=>{A.unbuildT({dataset:{id:'ub1'}})}");pg.wait_for_timeout(200)
        ck(t+'прямой вызов после начала ничего не меняет',pg.evaluate(T)['st']=='live' and pg.evaluate(T)['res']==1,pg.evaluate(T))
        # гость и чужой клуб
        pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ub1');T.results={};S.session=null;UI.tmenu='ub1';render()}");pg.wait_for_timeout(200)
        ck(t+'гость пункта не видит',pg.evaluate("()=>!document.querySelector('[data-act=askUnbuild]')"))
        pg.evaluate("()=>{A.unbuildT({dataset:{id:'ub1'}});A.askUnbuild({dataset:{id:'ub1'}})}");pg.wait_for_timeout(200)
        ck(t+'гость не может отменить',pg.evaluate(T)['st']=='live')
        # завершённый турнир, этапы, встреча — нельзя
        ck(t+'закрытый, этапы, дочерний, встреча — нельзя',pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='ub1');const f=x=>canUnbuild(Object.assign({},T,x));return canUnbuild(T)&&!f({closed:true})&&!f({stages:{ids:[]}})&&!f({parent:'x'})&&!f({match:true})&&!f({status:'reg'})&&!f({results:{a:{}}})}"))
        pg.context.close()
    print(('unbuild ok' if not bad else 'UNBUILD FAIL '+'; '.join(bad)),errs);b.close()
