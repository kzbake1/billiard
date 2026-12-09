# главная: не начатый турнир с прошедшей датой скрыт, на странице клуба остаётся (09.12.2026)
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('file:///home/claude/site_t/index.html#home');pg.wait_for_timeout(1500)
    r=pg.evaluate("""()=>{const td=new Date(Date.now()+5*36e5).toISOString().slice(0,10),y=new Date(Date.now()+5*36e5-864e5).toISOString().slice(0,10),tm=new Date(Date.now()+5*36e5+864e5).toISOString().slice(0,10);
     const mk=(id,title,date)=>({id,title,date,status:'reg',format:'se',players:[],results:{},pub:true,clubId:'cx'});
     S.clubs.push({id:'cx',name:'Клуб Х'});S.tournaments.push(mk('s1','ВЧЕРА',y),mk('s2','СЕГОДНЯ',td),mk('s3','ЗАВТРА',tm));location.hash='#home';render();
     const h=document.getElementById('app').innerText;const out={home:['ВЧЕРА','СЕГОДНЯ','ЗАВТРА'].map(x=>x+':'+h.includes(x)).join(' ')};
     location.hash='#c-cx';render();const c=document.getElementById('app').innerText;out.club=['ВЧЕРА','СЕГОДНЯ','ЗАВТРА'].map(x=>x+':'+c.includes(x)).join(' ');return out}""")
    ok=r['home']=='ВЧЕРА:false СЕГОДНЯ:true ЗАВТРА:true' and r['club']=='ВЧЕРА:true СЕГОДНЯ:true ЗАВТРА:true' and not errs
    print('soon_past','ok' if ok else 'FAIL',r,errs)
