// 30.12.2026: убрать игрока из идущего турнира, поменять победителя после следующих встреч, «Игра до побед» по ходу. Ожидается «fails 0»
globalThis.location={hostname:'test.kazbilliard.com',hash:'',origin:'https://test.kazbilliard.com'};const fs=require('fs');const h=fs.readFileSync(__dirname+'/../index.html','utf8');
let js=h.split('<script>').find(x=>x.includes('/* ============ helpers'));
const flowSrc=js.slice(js.indexOf('function flow(T)'),js.indexOf('const UNI_X='));js=js.split('/* ============ helpers')[0].replace(/function save\(\)\{[^\n]*\n/,'function save(){}\n');
const has=/const FLOW\s*=|let FLOW\s*=|var FLOW\s*=/.test(js);
eval(js+(has?'':';var FLOW={};')+(js.includes('function flow(T)')?'':flowSrc)+';globalThis.E={build,simulate,lateSpots,outTry,swapTry,raceSet,seatSlots};');
let fails=0;const FL=(...a)=>{fails++;if(fails<15)console.log('FAIL',...a)};const cpy=o=>JSON.parse(JSON.stringify(o));let uidn=0;
const mkT=(f,n,po,w)=>({id:'t'+(uidn++),results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:f,raceTo:2,status:'live',playoff:po,bv:4,po2:1,groups:{count:2,advance:2},wide:w?1:undefined,third:n%3===0});
const cfg=[];for(let n=6;n<=40;n+=1){cfg.push(['se',n,'auto']);for(const po of ['auto',4,8,16]){cfg.push(['de',n,po]);cfg.push(['de',n,po,1])}if(n<=12)cfg.push(['rr',n,'auto'])}
const okB=(T,t)=>{const b=E.build(T),seen=new Set();b.all.forEach(m=>[m.a,m.b].forEach(s=>s.t==='p'&&seen.add(s.id)));const L=T.players.filter(p=>!seen.has(p.id));if(L.length)FL(t,'вне сетки',L.map(p=>p.id));return b};
const started=(T,id)=>Object.values(T.results).some(r=>(r.a===id||r.b===id)&&(r.done||r.live));
let outs=0,no=0,sw=0,swno=0,late=0;
for(const [f,n,po,w] of cfg)for(const k of [0,3,7]){const T=mkT(f,n,po,w);E.simulate(T,k);const tag=[f,n,po,w||0,k].join('/');
  const snap=E.build(T).all.filter(m=>m.state==='done').map(m=>[m.id,m.a.id,m.b.id,m.res.sa]);
  for(const p of T.players){if(started(T,p.id)){if(E.outTry(cpy(T),p.id))FL(tag,'убрал игравшего');continue}
    const o=E.outTry(cpy(T),p.id);if(!o){no++;continue}outs++;const X=cpy(o.T);const b=okB(X,tag+' убран '+p.id);const by={};b.all.forEach(m=>by[m.id]=m);
    for(const [id,a,c,sa] of snap){const x=by[id];if(!x||x.a.id!==a||x.b.id!==c||x.res.sa!==sa)FL(tag,'сыгранное изменилось',id)}
    // опоздавший потом может занять свободное место
    const ls=E.lateSpots(X);if(ls.spots&&outs%5===0){late++;for(const s of ls.spots.slice(0,3)){const Y=cpy(X);Y.players.push(Object.assign({id:'L',name:'L',no:99},s.extra));okB(Y,tag+' опоздавший после ухода');E.simulate(Y,9999);const q=E.build(Y);if(!q.finished)FL(tag,'с опоздавшим не доигран')}}
    // второй уход подряд
    const p2=X.players.find(q=>!started(X,q.id));if(p2){const o2=E.outTry(cpy(X),p2.id);if(o2)okB(cpy(o2.T),tag+' второй уход')}
    E.simulate(X,9999);const e=E.build(X);const pl=e.places?e.places.flatMap(q=>q.ids):[];if(!e.finished||new Set(pl).size!==X.players.length)FL(tag,'не доигран после ухода',p.id,e.finished,pl.length,X.players.length)}
}
for(const [f,n,po,w] of cfg)if(f!=='rr')for(const k of [9,9999]){const T=mkT(f,n,po,w);E.simulate(T,k);const tag=[f,n,po,w||0,k].join('/');const b=E.build(T);
  for(const m of b.all.filter(m=>m.state==='done')){const r=m.res,o=E.swapTry(cpy(T),m.id,r.sb,r.sa);if(!o){swno++;continue}sw++;
    const X=cpy(T);X.results=cpy(o.results);const c=okB(X,tag+' смена '+m.id);if(c.all.filter(x=>x.state==='done').length!==b.all.filter(x=>x.state==='done').length)FL(tag,'пропали встречи',m.id);if(c.finished!==b.finished)FL(tag,'finished',m.id);
    const nm=c.all.find(x=>x.id===m.id);if(nm.winner.id!==m.loser.id)FL(tag,'победитель не сменился');
    const back=E.swapTry(X,m.id,r.sa,r.sb);if(!back)FL(tag,'обратно нельзя',m.id);else for(const i in T.results){const A=T.results[i],B=back.results[i];if(A.a!==B.a||A.b!==B.b||A.sa!==B.sa)FL(tag,'обратно не то',m.id,i)}}
}
// swapTry возвращает null, если дальше ничего не сыграно: тогда работает обычная правка счёта
{const T=mkT('de',16,'auto');E.simulate(T,1);const m=E.build(T).all.find(m=>m.state==='done');if(E.swapTry(T,m.id,m.res.sb,m.res.sa))FL('смена без следующих')}
// норма побед
{const R=(sa,sb,x)=>Object.assign({a:'p0',b:'p1',sa,sb,done:true},x);const T={raceTo:4,results:{a:R(2,0,{forced:true}),b:R(4,1),c:R(3,1,{forced:true}),d:R(1,0,{forced:true}),e:R(5,2,{race:5}),t:R(0,0,{tp:'a'})}};
 if(E.raceSet(T,2)!==''||T.raceTo!==2)FL('норма 4→2');const q=T.results;if(q.a.forced||q.a.race)FL('2:0 стало обычным');if(q.b.race!==4)FL('4:1 осталось до 4');if(q.c.race!==4||!q.c.forced)FL('3:1');if(!q.d.forced||q.d.race)FL('1:0');if(q.e.race!==5)FL('своя норма');if(q.t.race)FL('тп');
 const U={raceTo:2,results:{a:R(2,0),l:{a:'p2',b:'p3',sa:1,sb:0,live:true}}};if(E.raceSet(U,3)!==''||U.results.a.race!==2||U.results.a.forced)FL('2→3');
 const V={raceTo:4,results:{l:{a:'p2',b:'p3',sa:3,sb:0,live:true}}};if(!E.raceSet(V,2)||V.raceTo!==4)FL('идущая 3:0 при 2')}
console.log('ушли',outs,'нельзя',no,'с опоздавшим',late,'смен',sw,'нельзя',swno,'fails',fails);
