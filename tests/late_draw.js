// жребий опоздавшего: повторное открытие окна даёт то же место, а между игроками места распределены ровно
globalThis.location={hostname:'test.kazbilliard.com',hash:'',origin:'https://test.kazbilliard.com'};const fs=require('fs');const h=fs.readFileSync(__dirname+'/../index.html','utf8');
let js=h.split('<script>').find(x=>x.includes('/* ============ helpers')).split('/* ============ helpers')[0];js=js.replace(/function save\(\)\{[^\n]*\n/,'function save(){}\n');
eval(js+';globalThis.E={lateDraw};');let bad=0;const ok=(c,m)=>{if(!c){bad++;console.log('FAIL',m)}};
for(const n of [2,3,7,10,30]){const sp=[...Array(n)].map((_,i)=>({extra:{seat:23+i}}));const cnt=Array(n).fill(0),K=n*400;
  for(let i=0;i<K;i++){const T={id:'t'+(i%97)},p={last:'Иванов'+i,first:'Али'};const a=E.lateDraw(T,p,sp);cnt[sp.indexOf(a)]++;
    ok(E.lateDraw(T,p,sp)===a,'повтор');ok(E.lateDraw(T,{last:' иванов'+i,first:'АЛИ '},[...sp].reverse())===a,'порядок и регистр');
    const w=sp.filter((s,j)=>s===a||j%2);ok(E.lateDraw(T,p,w)===a,'другие места ушли — своё осталось');}
  const m=Math.max(...cnt),l=Math.min(...cnt);ok(m<500&&l>300,'ровность '+n+' '+l+'..'+m);console.log('мест',n,'на каждое',l+'..'+m)}
// сам жребий вызывается в окне, случайного выбора больше нет
ok(/lateDraw\(T,p,r\.spots\)/.test(h)&&!/Math\.random\(\)\*r\.spots/.test(h),'окно');
console.log('fails',bad);process.exit(bad?1:0);
