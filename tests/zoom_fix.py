# Масштаб сетки на телефонах, где CSS zoom не уменьшает текст: запасной путь (transform) даёт ту же картинку, что обычный zoom. Ожидается «zoom_fix ok» и [].
# В Chromium zoom работает правильно, поэтому сравниваем: обычный путь (zfix=0) и запасные (zfix=1, zfix=2) должны совпадать по положению и размеру карточек и текста.
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""(o)=>{S.session=o.own?'c-1':null;save=()=>{};try{localStorage.setItem('kb-zoom','1')}catch(e){}
  const P=Array.from({length:o.n},(_,i)=>({id:'z'+i,first:'Игрок',last:'Фамилия'+'абвгдежзиклмнопрстуфхцчшэюяабвгдежзиклмнопрстуфхцчшэюяабвгдежзикл'[i],name:'x',no:i+1,seed:false}));
  S.tournaments=S.tournaments.filter(t=>t.id!=='zf');
  S.tournaments.push({id:'zf',clubId:'c-1',title:'Масштаб',format:o.fmt,playoff:o.fmt==='de'?8:undefined,bv:4,raceTo:2,status:'live',drawn:true,pub:true,date:'2026-12-20',players:P,results:{'w1-1':{a:'z2',b:'z3',sa:2,sb:0,done:true}},applications:[]});
  location.hash='#t-zf';UI.tab['zf']='grid';render()}"""
GEO="""()=>{const zm=document.querySelector('.zm');const sc=zm.closest('.uni,.bracket')||zm.parentElement;const R=e=>{const r=e.getBoundingClientRect();return [r.left+sc.scrollLeft,r.top+scrollY,r.width,r.height].map(x=>Math.round(x*10)/10)};
  const cards=[...zm.querySelectorAll('.m')].slice(0,40).map(R);const names=[...zm.querySelectorAll('.m .n')].slice(0,40).map(R);/* 25.12.2026: названия раундов на телефоне закреплены — меряем их обычное место, без закрепления (само закрепление — в sticky_rounds.py) */const ns=document.createElement('style');ns.textContent='.zt .round-title{position:static!important;transform:none!important}';document.head.appendChild(ns);const tt=[...zm.querySelectorAll('.round-title')].slice(0,8).map(R);ns.remove();
  const mid=zm.querySelector('.bk-mid');return {z:ZOOM,fix:ZFIX,zoomCss:zm.style.zoom,tr:zm.style.transform,box:R(zm),sw:sc.scrollWidth,cw:sc.clientWidth,cards,names,tt,mid:mid?R(mid):null,pct:(document.querySelector('.zoomer .zv')||{}).textContent,docW:document.documentElement.scrollWidth,vw:innerWidth}}"""
def close(a,b,tol):
    if a is None or b is None:return a==b
    if isinstance(a,list) and isinstance(b,list):
        return len(a)==len(b) and all(close(x,y,tol) for x,y in zip(a,b))
    return abs(a-b)<=tol
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:260]+']' if info!='' else ''))
    def page(fix,vw,vh,mob):
        pg=b.new_context(viewport={'width':vw,'height':vh},is_mobile=mob,has_touch=mob).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html'+('' if fix is None else '?zfix='+str(fix)));pg.wait_for_timeout(900);return pg
    # проба в исправном браузере ничего не включает
    pg=page(None,393,760,True);pg.evaluate(SET,{'n':28,'fmt':'de','own':True});pg.wait_for_timeout(500);g=pg.evaluate(GEO)
    ck('в исправном браузере проба = 0, обычный zoom',g['fix']==0 and g['tr']=='' and g['zoomCss']=='1',[g['fix'],g['tr'],g['zoomCss']])
    pg.context.close()
    for vw,vh,mob in ((393,760,True),(1280,800,False)):
        for fmt,n in (('de',28),('se',13)):
            pgs={f:page(f,vw,vh,mob) for f in (0,1,2)}
            for f,pg in pgs.items():pg.evaluate(SET,{'n':n,'fmt':fmt,'own':True});pg.wait_for_timeout(500)
            BASE={}
            def rel(g,key):
                bx,by=g['box'][0],g['box'][1]
                v=g[key]
                if v is None:return None
                one=lambda r:[r[0]-bx,r[1]-by,r[2],r[3]]
                return one(v) if key=='mid' else [one(r) for r in v]
            def scaled(v,k):
                if v is None:return None
                if not v:return v
                return [x*k for x in v] if not isinstance(v[0],list) else [[x*k for x in r] for r in v]
            def near0(a,b):
                # рядом с обычным zoom: по горизонтали точно, по вертикали обычный zoom округляет высоту строк — на мелком масштабе до 7% — допуск 2px + 8%
                if a is None or b is None:return a==b
                if a and isinstance(a[0],list):return len(a)==len(b) and all(near0(x,y) for x,y in zip(a,b))
                return abs(a[0]-b[0])<=1.6 and abs(a[2]-b[2])<=1.6 and abs(a[1]-b[1])<=2+abs(b[1])*.08 and abs(a[3]-b[3])<=2+abs(b[3])*.08
            for z in (1,0.7,0.62,0.4,0.8,1.5,1):
                G={}
                for f,pg in pgs.items():
                    pg.evaluate("(z)=>{setZoom(z)}",z);pg.wait_for_timeout(350);G[f]=pg.evaluate(GEO)
                    if z in (1,0.7) and (f,z) not in BASE:BASE[(f,z)]=G[f]
                t=f'{vw} {fmt} {int(z*100)}%: '
                ck(t+'проба переопределена адресом',G[1]['fix']==1 and G[2]['fix']==2 and G[0]['fix']==0,[G[k]['fix'] for k in G])
                for f in (1,2):
                    tt=t+f'путь {f}: '
                    for key,nm in (('cards','карточки'),('names','текст имён'),('tt','заголовки раундов'),('mid','линия середины')):
                        ck(tt+nm+' рядом с обычным zoom',near0(rel(G[f],key),rel(G[0],key)),[rel(G[f],key) if key=='mid' else rel(G[f],key)[:2],rel(G[0],key) if key=='mid' else rel(G[0],key)[:2]])
                    ck(tt+'высота сетки как у обычного zoom',abs(G[f]['box'][3]-G[0]['box'][3])<=3+G[0]['box'][3]*.06,[G[f]['box'],G[0]['box']])
                    ck(tt+'ширина прокрутки та же',abs(G[f]['sw']-G[0]['sw'])<=3,[G[f]['sw'],G[0]['sw']])
                    ck(tt+'страница не шире экрана',G[f]['docW']<=G[f]['vw']+1,[G[f]['docW'],G[f]['vw']])
                    ck(tt+'процент на кнопке верный',G[f]['pct']==f'{int(round(z*100))}%',G[f]['pct'])
                # путь 2 — точное уменьшение картинки 100%: текст и рамки меняются строго вместе
                # (маленькая сетка 'se' растянута по высоте области и при каждом масштабе раскладывается заново — для неё точное сравнение не подходит)
                for key in (('cards','names','tt','mid') if fmt=='de' else ()):
                    ck(t+'путь 2: '+key+' = картинка 100% × масштаб',close(rel(G[2],key),scaled(rel(BASE[(2,1)],key),z),1.2),[key])
                if z<.7:
                    for key in (('cards','names','tt','mid') if fmt=='de' else ()):
                        ck(t+'путь 1: '+key+' = картинка 70% × добор',close(rel(G[1],key),scaled(rel(BASE[(1,0.7)],key),z/.7),1.2),[key])
                else:
                    ck(t+'путь 1: от 70% совпадает с обычным zoom',close(G[1]['cards'],G[0]['cards'],.6) and close(G[1]['names'],G[0]['names'],.6))
                ck(t+'путь 2 при не-100% идёт через transform, при 100% — без него',(G[2]['tr']=='' and G[2]['zoomCss']=='1') if z==1 else ('scale' in G[2]['tr'] and G[2]['zoomCss']=='1'),[G[2]['tr'],G[2]['zoomCss']])
                ck(t+'путь 1: до 70% обычный zoom, ниже — добор',(G[1]['tr']=='') if z>=.7 else ('scale' in G[1]['tr'] and G[1]['zoomCss']=='0.7'),[G[1]['tr'],G[1]['zoomCss']])
            # кнопки − и + и перерисовка страницы
            for f in (1,2):
                pg=pgs[f];pg.evaluate("()=>setZoom(.62)");pg.wait_for_timeout(300);a=pg.evaluate(GEO)
                pg.evaluate("()=>render()");pg.wait_for_timeout(450);r2=pg.evaluate(GEO)
                ck(f'{vw} {fmt} путь {f}: после перерисовки масштаб тот же',close(rel(r2,'cards'),rel(a,'cards'),1.6) and ('scale' in r2['tr']),[r2['tr'],rel(r2,'cards')[:1],rel(a,'cards')[:1]])
                pg.click('.zoomer [data-d="1"]');pg.wait_for_timeout(350);u=pg.evaluate(GEO)
                ck(f'{vw} {fmt} путь {f}: «+» увеличивает',u['z']>0.62 and u['cards'][0][2]>a['cards'][0][2],[u['z'],u['cards'][0],a['cards'][0]])
                pg.click('.zoomer .zv');pg.wait_for_timeout(350);u=pg.evaluate(GEO)
                ck(f'{vw} {fmt} путь {f}: нажатие на процент возвращает 100% без transform',u['z']==1 and u['tr']=='' and u['pct']=='100%',[u['z'],u['tr'],u['pct']])
            # щипок на телефоне: превью не прыгает, итог как у обычного пути
            if mob:
                out={}
                for f,pg in pgs.items():
                    pg.evaluate("()=>{setZoom(1);render()}");pg.wait_for_timeout(350)
                    pg.evaluate("()=>{const zm=document.querySelector('.zm');const sc=zm.closest('.uni,.bracket')||zm.parentElement;sc.scrollLeft=0;sc.scrollTop=0;scrollTo(0,0);setZoom(.8)}");pg.wait_for_timeout(350)
                    out[f]=pg.evaluate("""async()=>{const zm=document.querySelector('.zm');const c=zm.querySelector('.m');const r0=c.getBoundingClientRect();const cx=r0.left+r0.width/2,cy=r0.top+r0.height/2;
                      const T=(dx)=>[new Touch({identifier:1,target:c,clientX:cx-dx,clientY:cy}),new Touch({identifier:2,target:c,clientX:cx+dx,clientY:cy})];
                      const ev=(type,ts)=>c.dispatchEvent(new TouchEvent(type,{bubbles:true,cancelable:true,touches:ts,targetTouches:ts,changedTouches:ts}));
                      ev('touchstart',T(60));const s0=c.getBoundingClientRect();ev('touchmove',T(60));const s1=c.getBoundingClientRect();ev('touchmove',T(40));const s2=c.getBoundingClientRect();
                      c.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],targetTouches:[],changedTouches:T(40)}));await new Promise(r=>setTimeout(r,350));const s3=c.getBoundingClientRect();
                      const mid=r=>[Math.round(r.left+r.width/2),Math.round(r.top+r.height/2),Math.round(r.width*10)/10];return {before:mid(r0),start:mid(s0),same:mid(s1),small:mid(s2),after:mid(s3),z:ZOOM,tr:zm.style.transform,pct:document.querySelector('.zoomer .zv').textContent}}""")
                t=f'{vw} {fmt} щипок: '
                for f in (1,2):
                    o=out[f];o0=out[0]
                    ck(t+f'путь {f}: начало жеста не сдвигает сетку',close(o['start'],o['before'],1.5) and close(o['same'],o['before'],1.5),o)
                    ck(t+f'путь {f}: превью как у обычного пути',close([o['small'][i]-o['before'][i] for i in range(3)],[o0['small'][i]-o0['before'][i] for i in range(3)],2),[o['small'],o['before'],o0['small'],o0['before']])
                    ck(t+f'путь {f}: итог как у обычного пути',close([o['after'][i]-o['before'][i] for i in range(3)],[o0['after'][i]-o0['before'][i] for i in range(3)],3) and abs(o['z']-o0['z'])<.011 and o['pct']==o0['pct'],[o['after'],o['before'],o0['after'],o0['before'],o['z'],o0['z']])
            for pg in pgs.values():pg.context.close()
    print(('zoom_fix ok' if not bad else 'ZOOM_FIX FAIL ('+str(len(bad))+') '+'; '.join(bad[:14])),errs);b.close()
