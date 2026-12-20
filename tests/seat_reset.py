# Опоздавший игрок держит закреплённое место (seat) только в своей сетке. После «Отменить сетку», новой жеребьёвки и новой схемы место снимается — в новой сетке никто не теряется. Ожидается «seat_reset ok» и [].
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
MK="""(o)=>{S.session='c-1';window.__saved=0;save=()=>{window.__saved++};
  const P=Array.from({length:o.n},(_,i)=>({id:'u'+i,first:'Игрок',last:'Номер'+(i+1),name:'Номер'+(i+1)+' Игрок',no:i+1,seed:false}));
  if(o.late)P.push({id:'late',first:'Опоздавший',last:'Игрок',name:'Игрок Опоздавший',no:o.late,seat:o.late,seed:false});
  S.tournaments=S.tournaments.filter(t=>t.id!=='sr1');
  S.tournaments.push({id:'sr1',clubId:'c-1',title:'Места опоздавших',format:o.format||'de',playoff:16,bv:4,third:false,raceTo:2,status:o.status||'live',drawn:true,seeds:0,pub:true,date:'2026-12-20',players:P,results:{},applications:[]});
  location.hash='#t-sr1';UI.tab['sr1']=o.status==='reg'?'people':'grid';UI.tmenu=null;render()}"""
LOST="""()=>{const T=S.tournaments.find(t=>t.id==='sr1');const b=build(T);const seen=new Set();b.all.forEach(m=>{if(m.a&&m.a.t==='p')seen.add(m.a.id);if(m.b&&m.b.t==='p')seen.add(m.b.id)});
  return {lost:T.players.filter(p=>!seen.has(p.id)).map(p=>p.last).join(','),n:T.players.length,seats:T.players.filter(p=>p.seat||typeof p.lgrp==='number').length,warn:!!document.querySelector('.lost-w'),st:T.status,name:b.name}}"""
ADD="(k)=>{const T=S.tournaments.find(t=>t.id==='sr1');for(let i=0;i<k;i++)T.players.push({id:'n'+i,first:'Новый',last:'Игрок'+i,name:'x',seed:false});render()}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)+']' if info!='' else ''))
    pg=b.new_context(viewport={'width':1280,'height':900}).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(900)
    # 0. опоздавший в идущей сетке стоит на своём месте, никто не потерян
    pg.evaluate(MK,{'n':27,'late':29});pg.wait_for_timeout(300);r=pg.evaluate(LOST)
    ck('в идущей сетке опоздавший на месте, потерь нет',r['lost']=='' and r['seats']==1 and not r['warn'],r)
    # 1. как было в клубе: отменили сетку, добавили людей, жеребьёвка, сетка заново
    pg.click('[data-act=tmenu]');pg.wait_for_timeout(200);pg.click('[data-act=askUnbuild]');pg.wait_for_timeout(200);pg.click('[data-act=unbuildT]');pg.wait_for_timeout(300);r=pg.evaluate(LOST)
    ck('«Отменить сетку» снимает закреплённое место',r['st']=='reg' and r['seats']==0 and r['n']==28,r)
    pg.evaluate(ADD,8);pg.wait_for_timeout(200)
    pg.click('[data-act=drawOpen]');pg.wait_for_timeout(200);pg.click('#modal [data-act=drawApply]');pg.wait_for_timeout(300)
    pg.click('[data-act=schOpen]');pg.wait_for_timeout(300);pg.click('#modal [data-act=schApply]');pg.wait_for_timeout(400);r=pg.evaluate(LOST)
    ck('после отмены сетки и новой жеребьёвки все 36 в сетке',r['st']=='live' and r['n']==36 and r['lost']=='' and not r['warn'],r)
    # 2. старые данные: место осталось у игрока в подготовке (как у «БК Талисман») — жеребьёвка и схема его снимают
    for way in ('drawApply','manual','schemeOnly'):
        pg.evaluate(MK,{'n':35,'late':29,'status':'reg'});pg.wait_for_timeout(250)
        pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='sr1');T.players.forEach((p,i)=>p.no=i+1);render()}");pg.wait_for_timeout(150)
        if way=='drawApply':
            pg.click('[data-act=drawOpen]');pg.wait_for_timeout(200);pg.click('#modal [data-act=drawApply]');pg.wait_for_timeout(300)
            ck(way+': случайная жеребьёвка снимает место',pg.evaluate(LOST)['seats']==0)
        elif way=='manual':
            pg.click('[data-act=drawOpen]');pg.wait_for_timeout(200);pg.click('#modal [data-act=drawMan]');pg.wait_for_timeout(250);pg.click('#modal [data-act=drawManSave]');pg.wait_for_timeout(300)
            ck(way+': ручная жеребьёвка снимает место',pg.evaluate(LOST)['seats']==0,pg.evaluate(LOST))
        pg.click('[data-act=schOpen]');pg.wait_for_timeout(300);pg.click('#modal [data-act=schApply]');pg.wait_for_timeout(400);r=pg.evaluate(LOST)
        ck(way+': в новой сетке все 36, предупреждения нет',r['st']=='live' and r['n']==36 and r['lost']=='' and r['seats']==0 and not r['warn'],r)
    # 3. «Отменить жеребьёвку» тоже снимает место
    pg.evaluate(MK,{'n':35,'late':29,'status':'reg'});pg.wait_for_timeout(250)
    pg.evaluate("()=>A.undrawT({dataset:{id:'sr1'}})");pg.wait_for_timeout(250);r=pg.evaluate("()=>{const T=S.tournaments.find(t=>t.id==='sr1');return {seats:T.players.filter(p=>p.seat).length,drawn:!!T.drawn,n:T.players.length}}")
    ck('«Отменить жеребьёвку» снимает место',r['seats']==0 and r['drawn'] is False and r['n']==36,r)
    # 4. разные размеры: после отмены сетки с опоздавшим и добора никто не теряется
    worst=pg.evaluate("""()=>{const bad=[];for(let n=5;n<=60;n++)for(const add of [0,1,5,9]){const P=Array.from({length:n},(_,i)=>({id:'u'+i,first:'И',last:'Ф'+(i+1),name:'x',no:i+1,seed:false}));
      const T={id:'x'+n+'_'+add,clubId:'c-1',title:'t',format:'de',playoff:'auto',bv:4,raceTo:2,status:'live',drawn:true,players:P,results:{},applications:[]};
      const b0=build(T);const N=b0.all.length;T.players.push({id:'late',first:'О',last:'Поздний',name:'x',no:n+2,seat:n+2,seed:false});
      T.status='reg';T.results={};unseat(T);for(let i=0;i<add;i++)T.players.push({id:'a'+i,first:'Н',last:'Д'+i,name:'x',seed:false});T.players.forEach((p,i)=>p.no=i+1);T.status='live';
      const b=build(T);const seen=new Set();b.all.forEach(m=>{if(m.a&&m.a.t==='p')seen.add(m.a.id);if(m.b&&m.b.t==='p')seen.add(m.b.id)});const lost=T.players.filter(p=>!seen.has(p.id));if(lost.length)bad.push(n+'+'+add+':'+lost.map(p=>p.last).join(','))}return bad.join(' ')}""")
    ck('перебор размеров 5–60: потерь нет',worst=='',worst)
    print(('seat_reset ok' if not bad else 'SEAT_RESET FAIL '+'; '.join(bad)),errs);b.close()
