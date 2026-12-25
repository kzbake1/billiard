/* 26.12.2026: завершён ли турнир — считаем тем же движком, что и сайт (функция build из index.html).
   В базе у сыгранного турнира остаётся status 'live', поэтому ссылка в WhatsApp писала «Идёт игра». */
const fs=require('fs'),path=require('path'),vm=require('vm');let B=null;
function engine(){if(B)return B;const h=fs.readFileSync(path.join(__dirname,'..','index.html'),'utf8');
  const s=h.split('<script>').find(x=>x.includes('/* ============ storage & demo')&&x.includes('/* ============ engine'));if(!s)throw new Error('нет движка');
  const c=vm.createContext({location:{hostname:'kazbilliard.com',hash:'',origin:'https://kazbilliard.com'},console:{log(){},error(){},warn(){}}});
  vm.runInContext(s.split('/* ============ storage & demo')[0]+';globalThis.__b=build;',c,{timeout:2000});B=c.__b;return B}
/* reg | live | done | '' */
module.exports=function stOf(d,id){const st=String(d&&d.status||'');if(st==='archived')return'done';if(st!=='live'&&st!=='paused')return st.replace(/[^a-z]/g,'');
  if(d.closed)return'done';
  try{const T=Object.assign(JSON.parse(JSON.stringify(d)),{id});T.results=T.results||{};T.players=T.players||[];return engine()(T).finished?'done':'live'}catch(e){console.error('fin',e&&e.message);return'live'}};
