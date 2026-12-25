// bv3: в сжатой схеме сначала целиком заполняется раунд 1, «без соперника» — только во втором раунде; турнир доигрывается
globalThis.location={hostname:'test.kazbilliard.com',hash:'',origin:'https://test.kazbilliard.com'};const fs=require('fs');const h=fs.readFileSync(__dirname+'/../index.html','utf8');
let js=h.split('<script>').find(x=>x.includes('/* ============ helpers')).split('/* ============ helpers')[0];js=js.replace(/function save\(\)\{[^\n]*\n/,'function save(){}\n');
eval(js+';globalThis.E={build,simulate};');
let fails=0,n_=0;
for(const BV of [3,4])for(const po of ['auto',4,8,16])for(const [N,lo,hi] of [[16,9,12],[32,17,24],[64,33,48]])for(let n=lo;n<=hi;n++){n_++;
  const T={id:'t',results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:'de',raceTo:2,status:'live',playoff:po,bv:BV,po2:1};
  const b=E.build(T);const r1=b.wb[0].matches,r2=b.wb[1].matches;
  if(r1.length!==N/4||r1.some(m=>m.a.t!=='p'||m.b.t!=='p')){fails++;console.log('R1 not full',po,n)}
  const direct=r2.filter(m=>m.a.t==='p'||m.b.t==='p').length;if(direct!==n-N/2){fails++;console.log('R2 direct',po,n,direct)}
  const d=new Set();r2.forEach(m=>[m.a,m.b].forEach(s=>s.t==='p'&&d.add(s.id)));for(let i=0;i<n-N/2;i++)if(!d.has('p'+i)){fails++;console.log('first numbers not in R2',po,n);break}
  const seen=new Set();b.all.forEach(m=>[m.a,m.b].forEach(s=>s.t==='p'&&seen.add(s.id)));if(seen.size!==n){fails++;console.log('LOST',po,n)}
  E.simulate(T,99999);const b2=E.build(T);if(!b2.finished&&!b2.stop){fails++;console.log('not finished',po,n)}
  if(b2.all.some(m=>m.state==='wait'||m.state==='ready')){fails++;console.log('stuck',po,n)}
}
// bv4: в сжатой схеме победители нижней сетки выходят в другую половину олимпийки; у bv3 разводка прежняя
for(const [n,po,bv,exp] of [[24,16,3,'28,27,26,25,32,31,30,29'],[24,16,4,'29,30,31,32,25,26,27,28'],[18,16,4,'29,30,31,32,25,26,27,28'],[12,8,3,'14,13,16,15'],[12,8,4,'15,16,13,14'],[48,32,4,'57,58,59,60,61,62,63,64,49,50,51,52,53,54,55,56']]){n_++;
  const T={id:'x'+n+po+bv,results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:'de',raceTo:2,status:'live',playoff:po,bv,po2:1};
  const b=E.build(T),L=b.lb[b.lb.length-1].matches,P=b.rounds[0].matches;
  const got=L.map(m=>{const x=P.find(q=>q.a===m.winner||q.b===m.winner);return x?x.no:0}).join(',');if(got!==exp){fails++;console.log('po cross',n,po,bv,got)}}
console.log('r1first cases',n_,'fails',fails);
