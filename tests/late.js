// опоздавший игрок: встаёт в свободное место, сыгранное не меняется, турнир доигрывается
globalThis.location={hostname:'test.kazbilliard.com',hash:'',origin:'https://test.kazbilliard.com'};const fs=require('fs');const h=fs.readFileSync(__dirname+'/../index.html','utf8');
let js=h.split('<script>').find(x=>x.includes('/* ============ helpers')).split('/* ============ helpers')[0];js=js.replace(/function save\(\)\{[^\n]*\n/,'function save(){}\n');
eval(js+';globalThis.E={build,simulate,lateSpots};');
const BV=+process.env.BV||4;let fails=0,cases=0,added=0;
const snap=b=>Object.fromEntries(b.all.filter(m=>m.state==='done').map(m=>[m.id,m.a.id+'|'+m.b.id+'|'+m.res.sa+':'+m.res.sb]));
for(const f of ['se','de','rr','gp'])for(const po of (f==='de'?['auto',4,8,16]:['auto']))for(let n=5;n<=40;n++)for(const k of [0,1,3,8]){
  const T={id:'t',results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:f,raceTo:2,status:'live',playoff:po,bv:BV,po2:1,groups:{count:2,advance:2}};
  if(f==='rr'&&n>16)continue;E.simulate(T,k);const b0=E.build(T);const s0=snap(b0);const r=E.lateSpots(T);cases++;
  if(!r.spots)continue;
  for(const sp of r.spots){const T2=JSON.parse(JSON.stringify(T));T2.players.push(Object.assign({id:'L',name:'L',no:99},sp.extra));const b1=E.build(T2);const s1=snap(b1);
    for(const id in s0)if(s1[id]!==s0[id]){fails++;console.log('CHANGED',f,n,k,JSON.stringify(sp.extra),id);break}
    if(!b1.all.some(m=>(m.a.id==='L'||m.b.id==='L')&&(m.state==='ready'||(BV>=3&&m.state==='wait')))){fails++;console.log('NOMATCH',f,n,k,JSON.stringify(sp.extra))}
    {const seen=new Set();b1.all.forEach(m=>{if(m.a.t==='p')seen.add(m.a.id);if(m.b.t==='p')seen.add(m.b.id)});const lost=T2.players.filter(p=>!seen.has(p.id));if(lost.length){fails++;console.log('LOST',f,po,n,k,JSON.stringify(sp.extra),lost.map(p=>p.no))}}
    E.simulate(T2,99999);const b2=E.build(T2);const pl=b2.places?b2.places.flatMap(p=>p.ids):[];
    if(!b2.finished||!pl.includes('L')||new Set(pl).size!==n+1){fails++;console.log('NOFINISH',f,n,k,JSON.stringify(sp.extra),b2.finished,pl.length)}
    added++}
}
console.log('cases',cases,'added',added,'fails',fails);

// несколько опоздавших подряд: каждый раз все игроки остаются в сетке
let chainFails=0;
for(const pick of ['first','last','mid'])for(const po of ['auto',4,8,16])for(let n=6;n<=40;n++)for(const k of [0,2]){const T={id:'c',results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:'de',raceTo:2,status:'live',playoff:po};E.simulate(T,k);
  for(let j=0;j<5;j++){const r=E.lateSpots(T);if(!r.spots||!r.spots.length)break;const sp=r.spots[pick==='first'?0:pick==='last'?r.spots.length-1:r.spots.length>>1];T.players.push(Object.assign({id:'L'+j,name:'L'+j,no:sp.extra.seat||99},sp.extra));
    const b=E.build(T);const seen=new Set();b.all.forEach(m=>{if(m.a.t==='p')seen.add(m.a.id);if(m.b.t==='p')seen.add(m.b.id)});const lost=T.players.filter(p=>!seen.has(p.id));if(lost.length){chainFails++;console.log('CHAIN LOST',pick,po,n,k,j,lost.map(p=>p.id))}}}
console.log('chain fails',chainFails);
// перебор: до трёх опоздавших подряд, все варианты мест
let deepFails=0,deep=0;
const lostOf=T=>{const b=E.build(T);const seen=new Set();b.all.forEach(m=>{if(m.a.t==='p')seen.add(m.a.id);if(m.b.t==='p')seen.add(m.b.id)});return T.players.filter(p=>!seen.has(p.id))};
function rec(T,d,tag){if(d===0)return;const r=E.lateSpots(T);if(!r.spots)return;for(const sp of r.spots){const T2=JSON.parse(JSON.stringify(T));T2.players.push(Object.assign({id:'L'+d,name:'L',no:sp.extra.seat||99},sp.extra));deep++;const l=lostOf(T2);if(l.length){deepFails++;if(deepFails<4)console.log('DEEP LOST',tag,JSON.stringify(T2.players.filter(p=>p.seat).map(p=>p.seat)),l.map(p=>p.no))}else rec(T2,d-1,tag)}}
for(const po of [8,16])for(let n=10;n<=30;n++)for(const k of [0,3]){const T={id:'d',results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:'de',raceTo:2,status:'live',playoff:po,bv:BV,po2:1};E.simulate(T,k);rec(T,3,po+'/'+n+'/'+k)}
console.log('deep',deep,'deep fails',deepFails);
