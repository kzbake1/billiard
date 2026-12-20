# 21.12.2026: один игрок не играет в двух турнирах одновременно. Нельзя добавить игрока, который в другом идущем турнире ещё не выбыл.
# Разрешено: выбывший, финал после отбора, закрытый/завершённый/старый незакрытый/ещё не начатый турнир, этапы одного турнира. Ожидается «busy_else ok» и [].
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""()=>{const me=S.session;window.__saved=0;save=()=>{window.__saved++};const c=club(me);c.roster=c.roster||[];const today=kzDay(0);
  const N=['Алиев','Беков','Васильев','Гусев','Дмитриев','Ершов','Жуков','Зайцев','Иванов','Котов'];
  window.PL=N.map((l,i)=>({id:'b'+i,first:'Игрок',last:l,name:l+' Игрок',_by:me}));PL.forEach(p=>c.roster.push(p));
  const cp=(ids)=>ids.map((i,k)=>Object.assign({},PL[i],{no:k+1}));
  S.tournaments=S.tournaments.filter(t=>!/^bz/.test(t.id));
  // X — чужой идущий турнир сегодня: b0 победил b1 (b1 выбыл, b0 ждёт финала), b2 и b3 ещё не играли
  const X={id:'bzX',clubId:'c-other',title:'Чужой турнир',format:'se',third:false,raceTo:2,status:'live',drawn:true,pub:true,date:today,players:cp([0,1,2,3]),results:{}};
  const m=build(X).all.find(x=>x.state==='ready'&&[x.a.id,x.b.id].includes('b0'));X.results[m.id]={a:m.a.id,b:m.b.id,sa:m.a.id==='b0'?2:0,sb:m.a.id==='b0'?0:2,done:true,ts:Date.now(),start:Date.now()-6e5,end:Date.now()};
  window.XL=m.a.id==='b0'?m.b.id:m.a.id;window.XA=['b1','b2','b3'].filter(i=>i!==XL);
  // Q — остановленный отбор сегодня: b4 и b5 вышли в финал, встреч у них не осталось
  const Q={id:'bzQ',clubId:me,title:'Отбор',format:'de',playoff:4,bv:4,raceTo:2,status:'live',drawn:true,pub:true,date:today,stopAt:4,players:cp([4,5,6,7]).concat([1,2,3,4].map(i=>({id:'qf'+i,first:'Запас',last:'Игрок'+'абвг'[i-1],name:'x',no:4+i}))),results:{}};
  let g=0;while(g++<30){const mm=build(Q).all.find(x=>x.state==='ready');if(!mm)break;Q.results[mm.id]={a:mm.a.id,b:mm.b.id,sa:2,sb:0,done:true,ts:Date.now(),start:Date.now()-6e5,end:Date.now()}}
  // O — старый незакрытый турнир (5 дней назад, встречи давно): b8 там «не выбыл»
  const old=new Date(Date.now()+5*36e5-5*864e5).toISOString().slice(0,10);
  const O={id:'bzO',clubId:'c-other',title:'Старый незакрытый',format:'se',third:false,raceTo:2,status:'live',drawn:true,pub:true,date:old,players:cp([8,9,6,7]),results:{}};
  // T — свой турнир в подготовке
  const T={id:'bzT',clubId:me,title:'Мой турнир',format:'se',raceTo:2,status:'reg',pub:true,date:today,players:[],results:{},applications:[]};
  S.tournaments.push(X,Q,O,T);location.hash='#t-bzT';UI.tab['bzT']='people';render();if(!CUR||CUR.T!==T)CUR={T};
  const qa=stQuals(Q).map(p=>p.id);window.QQ=qa.filter(i=>/^b/.test(i)).sort();window.QO=['b4','b5','b6','b7'].filter(i=>!QQ.includes(i));window.QN=qa.length;return {quals:QQ,out:QO,qn:QN,stop:!!build(Q).stop,qReady:build(Q).all.filter(x=>x.state==='ready').length}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));bad=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:260]+']' if info!='' else ''))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(1100)
    pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1400)
    s0=pg.evaluate(SET);pg.wait_for_timeout(300)
    r=pg.evaluate("""()=>{const T=S.tournaments.find(t=>t.id==='bzT'),X=S.tournaments.find(t=>t.id==='bzX'),Q=S.tournaments.find(t=>t.id==='bzQ'),O=S.tournaments.find(t=>t.id==='bzO');const c=club(S.session);
      const B=id=>{const x=busyElse(id,T);return x?x.id:null};const has=id=>T.players.some(p=>p.id===id);const toastTxt=()=>(document.getElementById('toast')||{}).textContent||'';
      const out={};
      out.busy={b0:B('b0'),b1:B(XL),b2:B(XA[0]),b2b:B(XA[1]),quals:QQ.map(B),outs:QO.map(B),b8:B('b8'),none:B('zzz'),empty:B('')};
      // 1. из базы одним нажатием
      A.addR({dataset:{id:'b0'}});out.addR_b0=[has('b0'),toastTxt()];
      A.addR({dataset:{id:XL}});out.addR_b1=has(XL);
      A.addR({dataset:{id:QQ[0]}});out.addR_b4=has(QQ[0]);
      A.addR({dataset:{id:'b8'}});out.addR_b8=has('b8');
      // 2. через форму/Excel (addPlayer)
      {const q=PL.find(p=>p.id===XA[0]);out.addPlayer_b2=addPlayer(T,c,q.first,q.last,'','','',{},q);out.has_b2=has(XA[0])}
      {const q=PL.find(p=>p.id===QQ[1]);out.addPlayer_b5=addPlayer(T,c,q.first,q.last,'','','',{},q);out.has_b5=has(QQ[1])}
      // 3. варианты «другого» турнира
      const v={};X.closed=true;v.closed=B('b0');X.closed=false;
      X.status='reg';v.reg=B('b0');X.status='live';
      const keep=X.results;X.results=Object.assign({},keep);build(X).all.filter(m=>m.state==='ready').forEach(m=>{X.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true,ts:Date.now()}});
      let g=0;while(g++<5){const m=build(X).all.find(m=>m.state==='ready');if(!m)break;X.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true,ts:Date.now()}}
      v.finished=[!!build(X).finished,B('b0'),B(XA[0])];X.results=keep;
      X.parent='bzT';v.kid=B('b0');delete X.parent;T.parent='bzX';v.parent=B('b0');delete T.parent;X.parent='P1';T.parent='P1';v.sibling=B('b0');delete X.parent;delete T.parent;
      O.date=kzDay(0);v.oldToday=B('b8')===null?null:'bzO';O.date=new Date(Date.now()+5*36e5-5*864e5).toISOString().slice(0,10);
      O.results={z:{a:'b6',b:'b7',sa:0,sb:0,live:true,et:Date.now()-3600e3}};v.oldRecent=B('b8');O.results={};
      v.sameClub=(()=>{X.clubId=S.session;const r=B('b0');X.clubId='c-other';return r})();
      out.v=v;
      // 4. пары: участник пары занят в другом турнире
      const PX={id:'bzP',clubId:'c-other',title:'Парный',format:'se',raceTo:2,status:'live',drawn:true,pub:true,pair:true,date:kzDay(0),players:[{id:'pr1',name:'Котов / Иванов',members:[{id:'b9'},{id:'b8'}],no:1},{id:'pr2',name:'x',members:[{id:'q1'},{id:'q2'}],no:2}],results:{}};S.tournaments.push(PX);
      out.pairMember=B('b9');S.tournaments.splice(S.tournaments.indexOf(PX),1);
      out.saved=window.__saved;out.players=T.players.map(p=>p.id).join(',');out.expect=[XL,QQ[0],'b8',QQ[1]].join(',');return out}""")
    ck('отбор остановлен: четверо вышли в финал, встреч не осталось',s0['qn']==4 and s0['stop'] and s0['qReady']==0 and len(s0['quals'])>=2 and len(s0['out'])>=1,s0)
    B=r['busy']
    ck('занят: не выбывший в чужом идущем турнире (ждёт финала / ещё не играл)',B['b0']=='bzX' and B['b2']=='bzX' and B['b2b']=='bzX',B)
    ck('свободен: выбывший',B['b1'] is None,B)
    ck('свободен: вышедший в финал из отбора и выбывший из отбора',all(v is None for v in B['quals']) and all(v is None for v in B['outs']),B)
    ck('свободен: игрок старого незакрытого турнира',B['b8'] is None,B)
    ck('свободен: кого нет нигде, пустой id',B['none'] is None and B['empty'] is None,B)
    ck('из базы: занятый не добавлен, клуб видит причину',r['addR_b0'][0] is False and 'Игрок Алиев ещё играет в турнире «Чужой турнир» — в двух' in r['addR_b0'][1] and 'одновременно нельзя' in r['addR_b0'][1],r['addR_b0'])
    ck('из базы: выбывший, финалист отбора и игрок старого турнира добавлены',r['addR_b1'] and r['addR_b4'] and r['addR_b8'],[r['addR_b1'],r['addR_b4'],r['addR_b8']])
    ck('форма/Excel: занятый не добавлен, текст причины',r['has_b2'] is False and 'ещё играет в турнире' in (r['addPlayer_b2'] or ''),r['addPlayer_b2'])
    ck('форма/Excel: свободный добавлен',r['has_b5'] is True and r['addPlayer_b5']=='',r['addPlayer_b5'])
    v=r['v']
    ck('закрытый и не начатый турнир не мешают',v['closed'] is None and v['reg'] is None,v)
    ck('завершённый турнир не мешает',v['finished'][0] is True and v['finished'][1] is None and v['finished'][2] is None,v['finished'])
    ck('этапы одного турнира не мешают',v['kid'] is None and v['parent'] is None and v['sibling'] is None,v)
    ck('старый турнир с сегодняшней датой или недавними встречами — считается',v['oldToday']=='bzO' and v['oldRecent']=='bzO',v)
    ck('свой же клуб — правило то же',v['sameClub']=='bzX',v)
    ck('участник пары занят в парном турнире',r['pairMember']=='bzP',r['pairMember'])
    ck('в турнире только разрешённые',r['players']==r['expect'],[r['players'],r['expect']])
    # 5. опоздавший и замена в идущем турнире
    r2=pg.evaluate("""async()=>{const T=S.tournaments.find(t=>t.id==='bzT');T.players.forEach((p,i)=>p.no=i+1);T.drawn=true;T.status='live';render();CUR.T=T;CUR.b=build(T);
      document.body.insertAdjacentHTML('beforeend','<div id="lt-err"></div><div id="rp-err"></div>');
      await A.lateFind({dataset:{id:'b0'}});const late=document.getElementById('lt-err').textContent;const lateSet=!!UI.late;
      UI.rep={old:XL};await A.repFind({dataset:{id:XA[0]}});const rep=document.getElementById('rp-err').textContent;const repSet=!!(UI.rep&&UI.rep.p);
      UI.late={p:PL[0],sp:{extra:{seat:9}}};A.lateOk();const lateOk=T.players.some(p=>p.id==='b0');
      UI.rep={old:XL,p:PL.find(p=>p.id===XA[0])};A.repOk();const repOk=T.players.some(p=>p.id===XA[0]);
      return {late,lateSet,rep,repSet,lateOk,repOk,n:T.players.length}}""")
    ck('опоздавший: занятый не принимается',('ещё играет в турнире' in r2['late']) and not r2['lateSet'] and not r2['lateOk'],r2)
    ck('замена: занятый не принимается',('ещё играет в турнире' in r2['rep']) and not r2['repSet'] and not r2['repOk'] and r2['n']==4,json.dumps(r2,ensure_ascii=False)[-200:])
    print(('busy_else ok' if not bad else 'BUSY_ELSE FAIL '+'; '.join(bad)),errs);b.close()
