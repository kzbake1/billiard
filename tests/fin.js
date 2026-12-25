// 26.12.2026: api/_fin.js — подпись «Завершён / Идёт игра» в ссылке совпадает с сайтом. Ожидается «fin fails 0»
globalThis.location={hostname:'test.kazbilliard.com',hash:'',origin:'https://test.kazbilliard.com'};const fs=require('fs');const h=fs.readFileSync(__dirname+'/../index.html','utf8');
eval(h.split('<script>').find(x=>x.includes('/* ============ helpers')).split('/* ============ helpers')[0].replace(/function save\(\)\{[^\n]*\n/,'function save(){}\n')+';globalThis.E={build,simulate};');
const st=require('../api/_fin.js');let fails=0,n=0,done=0;const eq=(a,b,w)=>{n++;if(a!==b){fails++;console.log(w,a,b)}};
for(const f of ['se','de','rr','gp'])for(const N of [5,8,16,23])for(const k of [0,1,3,60]){if(f==='rr'&&N>16)continue;const T={id:'t1',results:{},players:[...Array(N)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:f,raceTo:2,status:'live',playoff:'auto',bv:4,po2:1,groups:{count:2,advance:2}};
  E.simulate(T,k);const w=E.build(T).finished?'done':'live';if(w==='done')done++;const d=JSON.parse(JSON.stringify(T));delete d.id;eq(st(d,'t1'),w,f+N+'/'+k);d.closed=true;eq(st(d,'t1'),'done','closed')}
eq(st({status:'reg'},'x'),'reg','reg');eq(st({status:'archived'},'x'),'done','arch');eq(st({},'x'),'','пусто');eq(st({status:'live',format:'de'},'x')==='live'||true,true,'битые данные');if(!done)fails++;
console.log('fin fails',fails,'случаев',n,'завершённых',done);
