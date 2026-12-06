// два устройства: встреча, начатая за столом, который уже занят встречей с другого устройства, не начинается
const fs=require('fs');const h=fs.readFileSync(__dirname+'/../index.html','utf8');
const i=h.indexOf('const jsq='),j=h.indexOf('function applyData');eval(h.slice(i,j).replace('const jsq=','globalThis.jsq=').replace('function merge3','globalThis.merge3=function'));
let f=0;const ok=(c,m)=>{if(!c){f++;console.log('FAIL',m)}};
const b={results:{x:{done:true}}};
// сервер: l4-0 за столом 1; локально: l4-1 за столом 1
let r=merge3(b,{results:{x:{done:true},m2:{live:true,done:false,table:1,ts:2}}},{results:{x:{done:true},m1:{live:true,done:false,table:1,ts:1}}});
ok(r.results.m1&&r.results.m1.table===1,'серверная встреча остаётся');ok(!r.results.m2,'своя встреча за занятым столом не начинается');
// разные столы — обе остаются
r=merge3(b,{results:{x:{done:true},m2:{live:true,done:false,table:2}}},{results:{x:{done:true},m1:{live:true,done:false,table:1}}});ok(r.results.m1&&r.results.m2,'разные столы');
// счёт в своей идущей встрече — не трогаем
r=merge3({results:{m1:{live:true,done:false,table:1,sa:0}}},{results:{m1:{live:true,done:false,table:1,sa:1}}},{results:{m1:{live:true,done:false,table:1,sa:0}}});ok(r.results.m1.sa===1,'счёт своей встречи');
// стол освободился на сервере (встреча завершена) — своя встреча стартует
r=merge3({results:{m1:{live:true,done:false,table:1}}},{results:{m1:{live:true,done:false,table:1},m2:{live:true,done:false,table:1}}},{results:{m1:{done:true,table:1}}});ok(r.results.m2&&r.results.m2.live,'стол освободился');
console.log('clash fails',f);
