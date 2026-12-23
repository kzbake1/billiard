# 23.12.2026: «Завершённые» по дням: на телефоне столбиком, на компьютере в одну строку
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
SEED="""()=>{const c=S.clubs[0];S.tournaments.length=0;
  const mk=(id,n,date,o)=>{const P=[...Array(n)].map((_,i)=>({id:id+i,name:'Игрок '+id+i,country:'Узбекистан'}));
    const T=Object.assign({id,title:'Турнир '+id,clubId:c.id,city:'Алматы',discipline:'Московская пирамида',format:'se',status:'live',players:P,results:{},pub:true,date},o||{});
    for(let i=0;i<200;i++){const m=build(T).all.find(x=>x.state==='ready');if(!m)break;T.results[m.id]={a:m.a.id,b:m.b.id,sa:2,sb:0,done:true}}S.tournaments.push(T)};
  mk('qa',16,'2026-12-10',{format:'de',stopAt:4});mk('wa',8,'2026-12-10',{category:'Международный'});mk('wb',4,'2026-12-10',{title:'Очень длинное название турнира <img src=x onerror=window.__h=1> понедельник'});
  mk('rg',4,'2026-12-05',{dateEnd:'2026-12-07'});mk('old',4,'2025-12-30');for(let i=0;i<7;i++)mk('z'+i,4,'2026-11-0'+(i+1));
  UI.homeMore=false;location.hash='home';render()}"""
bad=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w in (320,393,760,761,1280):
        pg=b.new_page(viewport={'width':w,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(900);pg.evaluate(SEED);pg.wait_for_timeout(200)
        r=pg.evaluate("""()=>{const q=s=>[...document.querySelectorAll('.hm-dn '+s)],vis=e=>e.getClientRects().length>0;const g=q('.dn-g');
          return {phone:q('.dn-l').some(vis),table:q('.z-lr').some(vis),sw:document.documentElement.scrollWidth,xss:!!window.__h,
           days:q('.dn-d').map(x=>x.innerText.replace(/\\s+/g,' ')),first:g[0].innerText,ids:[...g[0].querySelectorAll('.dn-c')].map(a=>a.getAttribute('href')),flags:g[0].querySelectorAll('.dn-r img').length,n:q('.dn-c').length,more:q('.z-more')[0].innerText}}""")
        ph=w<=760
        ok=r['phone'] and not r['table'] and r['sw']<=w and not r['xss'] and not errs and r['n']==10
        ok=ok and r['days'][0]=='10 декабря четверг' and '5–7 декабря 3 дня' in [d.replace(' – ','–') for d in r['days']] and r['ids']==['#t-wa','#t-wb','#t-qa'] and 'Отбор: 4 вышли в олимпийку' in r['first'] and r['flags']==1 and r['more'].strip()=='Показать все'
        # одна строка на компьютере: название, итог, игроки и стрелка не налезают друг на друга; на телефоне итог под названием
        g=pg.evaluate('''()=>[...document.querySelectorAll('.dn-c')].map(c=>{const R=s=>c.querySelector(s).getBoundingClientRect(),t=R('.dn-t b'),q=R('.dn-r'),n=R('.dn-p .z-num'),v=R('.dn-t>svg'),k=c.getBoundingClientRect();return {row:t.right<=q.left&&q.right<=n.left&&n.right<=v.left&&v.right<=k.right,col:q.top>=t.bottom,h:k.height}})''')
        ok=ok and all((x['col'] if ph else x['row'] and x['h']<=90) for x in g)
        pg.click('.hm-dn .z-more');pg.wait_for_timeout(200)
        z=pg.evaluate("[document.querySelectorAll('.dn-c').length,document.querySelector('.dn-l').innerText.includes('2025'),document.querySelector('.hm-dn .z-more').innerText]")
        ok=ok and z==[12,True,'Свернуть']
        pg.click('.dn-c');pg.wait_for_timeout(300);ok=ok and pg.evaluate("location.hash==='#t-wa'||location.pathname.endsWith('/t/wa')")
        if not ok:bad.append((w,r,errs,g))
        pg.close()
print('done_days','ok' if not bad else 'FAIL '+str(bad)[:3000])
