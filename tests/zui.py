# 19.12.2026: новый вид страниц (макет v5) — то, что ломалось при переносе и не должно сломаться снова:
# вкладки кликом, имя в «Поделиться» у игрока, меню клуба с «Выйти» на телефоне, столбец «Страна», страховка от ошибки в новом экране
from playwright.sync_api import sync_playwright
import os
mock=open(os.path.join(os.path.dirname(__file__),'mock.js')).read()
bad=[]
def ck(n,c,i=''):
    if not c:bad.append(n+(' :: '+str(i)[:120] if i!='' else ''))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for w in (1440,390):
        pg=b.new_page(viewport={'width':w,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:160]))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        T=pg.evaluate;W=pg.wait_for_timeout;t=f'[{w}] '
        pg.goto('http://localhost:8765/index.html#home');W(1200)
        T("""()=>{const c=S.clubs[0];const P=[...Array(8)].map((_,i)=>({id:'zu'+i,name:'Игрок Зет'+i,city:'Алматы',country:'Казахстан'}));
          const Q={id:'zq1',title:'Зет турнир',clubId:c.id,city:'Алматы',discipline:'Московская пирамида',format:'se',status:'live',players:P,results:{},pub:true,date:kzDay(-1)};
          for(let i=0;i<40;i++){const mm=build(Q).all.find(x=>x.state==='ready');if(!mm)break;Q.results[mm.id]={a:mm.a.id,b:mm.b.id,sa:2,sb:0,done:true}}
          S.tournaments.push(Q);location.hash='#t-zq1'}""");W(500)
        ck(t+'страница турнира в новом виде',T("document.body.classList.contains('z')&&!!document.querySelector('.tb-tw .z-tabs.tb-tabs')"))
        tabs=T("[...document.querySelectorAll('.z-tabs button')].map(b=>b.dataset.tab)")
        for tb in tabs:
            pg.click(f'.z-tabs button[data-tab={tb}]');W(250);ck(t+'вкладка '+tb,T("(document.querySelector('.z-tabs button.on')||{dataset:{}}).dataset.tab")==tb)
        # столбец «Страна»: одна страна — скрыт, разные — виден
        pg.click('.z-tabs button[data-tab=people]');W(250);h1=T("[...document.querySelectorAll('.pl-p thead th')].map(x=>x.textContent.trim()).join('|')")
        T("CUR.T.players[0].country='Кыргызстан';render()");W(250);h2=T("[...document.querySelectorAll('.pl-p thead th')].map(x=>x.textContent.trim()).join('|')")
        if 'Страна' in h2 or 'Страна' in h1:ck(t+'страна: скрыта при одной, видна при разных','Страна' not in h1 and 'Страна' in h2,(h1,h2))
        # игрок: «Поделиться» отдаёт имя
        pid=T("CUR.b.places[0].ids[0]");T(f"location.hash='#p-{pid}'");W(400);nm=T("(document.querySelector('.z-ph h1')||{}).textContent||''")
        T("window.__sh=null;navigator.share=d=>{window.__sh=d;return Promise.resolve()};try{navigator.clipboard.writeText=x=>{window.__cp=x;return Promise.resolve()}}catch(e){}")
        pg.click('[data-act=shareP]');W(300);sh=T("JSON.stringify(window.__sh||'')");ck(t+'поделиться игроком: имя в заголовке',(not sh or sh=='""') or (nm and nm in sh),(nm,sh))
        # страховка: новый экран упал — вместо пустой страницы короткое сообщение (прежней главной больше нет)
        T("window.__zt=zTRow;zTRow=function(){throw new Error('zui-test')};location.hash='#home'");W(400)
        ck(t+'страховка: при ошибке на главной — сообщение, не пустая страница',T("/Не удалось показать страницу/.test(document.getElementById('app').innerText)&&window.__zErr>0"),T("document.getElementById('app').innerText.slice(0,80)"))
        T("zTRow=window.__zt;window.__zErr=0;render()");W(300);ck(t+'после ошибки новый вид возвращается',T("document.body.classList.contains('z')&&!!document.querySelector('.hm-b')"))
        # клуб: значок в шапке -> меню с «Выйти»
        T("location.hash='#cabinet'");W(400);pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');W(1400)
        ck(t+'кабинет в новом виде',T("!!S.session&&!!document.querySelector('.z-band .z-tabs button[data-act=cbGo]')"))
        # страховка в кабинете: новая шапка упала — показан прежний кабинет
        T("window.__zc=zCabFix;zCabFix=function(){throw new Error('zui-test')};window.__zErr=0;render()");W(300)
        ck(t+'страховка: при ошибке в кабинете показан прежний кабинет',T("document.getElementById('app').innerText.length>50&&!document.body.classList.contains('z')&&window.__zErr>0"),T("document.getElementById('app').innerText.length"))
        T("zCabFix=window.__zc;window.__zErr=0;render()");W(300);ck(t+'кабинет: новый вид возвращается',T("document.body.classList.contains('z')&&!!document.querySelector('.z-band .z-tabs button[data-act=cbGo]')"))
        T("location.hash='#home'");W(300);pg.click('header .acc');W(300);lo=pg.locator('[data-act=logout]:visible');ck(t+'значок клуба открывает меню с «Выйти»',lo.count()>=1)
        if lo.count():
            bx=lo.first.bounding_box();ck(t+'«Выйти» на экране',bx['x']>=0 and bx['x']+bx['width']<=w,bx);lo.first.click();W(700);ck(t+'выход',T("!S.session"))
        ck(t+'нет ошибок скрипта',not [e for e in errs if 'zui-test' not in e],errs[:2]);pg.close()
print('zui ok' if not bad else 'ZUI FAIL '+str(bad))
