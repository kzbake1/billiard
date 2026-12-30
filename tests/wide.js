// 28.12.2026: полная сетка вместо сжатой (20 игроков — 32-16, а не 24-16): доигрывается, никто не теряется, места для опоздавших, обычная сетка не изменилась
globalThis.location={hostname:'test.kazbilliard.com',hash:'',origin:'https://test.kazbilliard.com'};const fs=require('fs');const h=fs.readFileSync('/home/claude/site/index.html','utf8');
const src=h.split('<script>').find(x=>x.includes('/* ============ helpers')).split('/* ============ helpers')[0].replace(/function save\(\)\{[^\n]*\n/,'function save(){}\n');
eval(src+';globalThis.E={build,simulate,deName,playoffK,nextPow2};');
let bad=0,cnt=0;const er=(...a)=>{bad++;if(bad<12)console.log('FAIL',...a)};
for(let n=9;n<=48;n++){const N=E.nextPow2(n);if(n>N*3/4)continue;for(const po of [4,8,16,0])for(const st of [0,4,8])for(const third of [false,true]){
  const K=E.playoffK({playoff:po},n);if(po&&K!==po)continue;if(st&&(!K||st>K))continue;if(st&&third)continue;cnt++;
  const T={id:'t',results:{},players:[...Array(n)].map((_,i)=>({id:'p'+i,name:'p'+i,no:i+1})),format:'de',playoff:po,raceTo:3,status:'live',po2:1,bv:4,wide:1,third};if(st)T.stopAt=st;
  const b0=E.build(T);const r1=b0.all.filter(m=>/^w1-/.test(m.id));if(r1.length!==N/2)er('раунд 1',n,po,r1.length);if(r1.some(m=>m.a.t==='bye'&&m.b.t==='bye'))er('пустая пара',n);
  E.simulate(T,9999);const b=E.build(T);if(b.all.some(m=>['ready','wait','live'].includes(m.state)))er('не доиграно',n,po,st);
  const L={};b.all.filter(m=>m.state==='done').forEach(m=>{L[m.loser.id]=(L[m.loser.id]||0)+1});if(!third&&Object.values(L).some(v=>v>2))er('больше двух поражений',n,po);
  if(st){const q=b.q?b.q.length:0;if(st<K&&q!==st)er('вышло',n,po,st,q)}else{const pl=b.places.flatMap(p=>p.ids);if(!b.finished||pl.length!==n||new Set(pl).size!==n)er('места',n,po,pl.length)}
}}
const D=(n,k,w)=>E.deName(n,k,w);if([D(20,16),D(20,16,1),D(20,8,1),D(10,4),D(10,4,1),D(40,16,1),D(25,16),D(25,16,1)].join()!=='24-16,32-16,32-8,12-4,16-4,64-16,32-16,32-16')er('названия');
console.log(bad?'wide FAIL '+bad:'wide ok '+cnt);
