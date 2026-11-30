# Сверка сеток с Tournament Service (charts.php, 28.11.2026): для новых турниров (bv=2) каждая встреча — откуда приходят игроки и посев — должна совпадать.
# Ожидается «ts ok 21/21».
EXP={'12-4': '3orv8w', '16-4': 'ovqyyx', '16-8': '1g3t7qd', '24-16': 'shbim9', '24-4': '1qtber6', '24-8': '1i4fm9x', '32-16': '1gnp4mr', '32-8': '1ipdczy', '48-16': '3xc9hr', '64-16': '1xe4ujx', '64-32': 'ng8ofm', '64-8': '19lww0e', '8-4': 'zane2x', 'd16': '194go7n', 'd32': 'k8t9lj', 'd4': 'tnk9zt', 'd64': 'ax5dbt', 'd8': '1tj69lk', 's16': 'n3okfb', 's32': 'xve1tr', 's8': '1sde7t1'}
from playwright.sync_api import sync_playwright
import json,sys
mock=open('/home/claude/site/tests/mock.js').read()
CFG={'s8':('se',8,0),'s12':('se',12,0),'s16':('se',16,0),'s24':('se',24,0),'s32':('se',32,0),'s48':('se',48,0),'s64':('se',64,0),
 '8-4':('de',8,4),'12-4':('de',12,4),'16-4':('de',16,4),'16-8':('de',16,8),'24-4':('de',24,4),'24-8':('de',24,8),'24-16':('de',24,16),'32-8':('de',32,8),'32-16':('de',32,16),'48-16':('de',48,16),'64-8':('de',64,8),'64-16':('de',64,16),'64-32':('de',64,32),
 'd4':('de',4,0),'d8':('de',8,0),'d16':('de',16,0),'d32':('de',32,0),'d64':('de',64,0)}
JS=r"""([f,n,k,po2])=>{const H=s=>{let h=5381;for(let i=0;i<s.length;i++)h=((h*33)^s.charCodeAt(i))>>>0;return h.toString(36)};
 const P=[...Array(n)].map((_,i)=>({id:'q'+(i+1),name:'S'+(i+1),first:'S',last:'S'+(i+1),no:i+1}));
 const T={id:'cmp'+f+n+k+po2,clubId:'c-1',title:'Т',format:f,playoff:f==='de'?k:undefined,raceTo:2,status:'live',drawn:true,date:'2026-11-28',players:P,results:{},pub:true,po2:po2||undefined,bv:po2?2:undefined,seedMode:'list'};
 const b=build(T);const fl=flow(T);const all=b.all;const by={};all.forEach(m=>by[m.no]={src:[]});
 for(const [s,d] of Object.entries(fl.w||{}))if(by[d])by[d].src.push(['W',+s]);for(const [s,d] of Object.entries(fl.l||{}))if(by[d])by[d].src.push(['L',+s]);
 all.forEach(m=>{[m.a,m.b].forEach(x=>{if(x&&x.t==='p'){const p=T.players.find(q=>q.id===x.id);by[m.no].src.push(['S',p.no])}})});
 const memo={};const lab=no=>{if(memo[no])return memo[no];const parts=by[no].src.map(([t,v])=>t==='S'?'S'+v:t+'('+lab(v)+')').sort();return memo[no]=H(parts.join('|'))};
 const r={};all.forEach(m=>r[m.no]=lab(m.no));const v=Object.values(r).sort().join(',');return {sum:v.length+':'+H(v)+':'+all.length,r}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_context().new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('file:///home/claude/site_t/index.html');pg.wait_for_timeout(900)
    out={}
    for po2 in (1,):
        for k,(f,n,K) in CFG.items():
            try:out[(k,po2)]=pg.evaluate(JS,[f,n,K,po2])
            except Exception as e:out[(k,po2)]={'sum':'ERR '+str(e)[:80],'r':{}}
    bad=[k for k in EXP if out[(k,1)]['sum'].split(':')[1]!=EXP[k]]
    print(('ts ok ' if not bad else 'TS FAIL '+','.join(bad)+' '),f'{len(EXP)-len(bad)}/{len(EXP)}',errs[:2])
