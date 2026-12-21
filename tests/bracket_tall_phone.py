# 21.12.2026: олимпийка выше окна на телефоне — встречи следующих кругов стоят напротив своих пар, средняя линия — посередине. Ожидается «bracket_tall_phone ok» и [].
import os,json
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read()
SET="""([n,fmt])=>{save=()=>{};const T={id:'bt'+n+fmt,clubId:'c-1',title:'Высокая сетка',discipline:'Московская пирамида',format:fmt,playoff:fmt==='de'?4:undefined,bv:4,raceTo:5,status:'live',drawn:true,pub:true,date:'2026-12-21',players:Array.from({length:n},(_,i)=>({id:'q'+i,first:'Игрок',last:'Номер'+(i+1),name:'x',no:i+1})),results:{},applications:[]};
 const m=build(T).all.find(x=>x.no===1);T.results[m.id]={a:m.a.id,b:m.b.id,sa:1,sb:0,live:true,done:false,table:1,ts:Date.now(),start:Date.now()};
 S.tournaments=S.tournaments.filter(t=>t.id!==T.id);S.tournaments.push(T);location.hash='#t-'+T.id;UI.tab[T.id]='grid';render();return T.id}"""
GEO="""(n)=>{const R=e=>{const r=e.getBoundingClientRect();return{t:r.top+scrollY,b:r.bottom+scrollY}};const by={};[...document.querySelectorAll('.bracket .mw')].forEach(e=>{const x=R(e.querySelector('.m'));by[+e.dataset.no]=(x.t+x.b)/2});
 const pairs=[];let no=n/2+1,a=1;for(let k=n/2;k>1;k/=2){for(let i=0;i<k/2;i++){pairs.push([no+i,a+2*i,a+2*i+1])}a=no;no+=k/2}
 const off=pairs.map(([m,x,y])=>by[m]==null||by[x]==null||by[y]==null?null:Math.round(by[m]-(by[x]+by[y])/2));
 const ln=document.querySelector('.bracket .bk-mid');const lt=ln?(r=>(r.top+r.bottom)/2+scrollY)(ln.getBoundingClientRect()):null;
 const br=document.querySelector('.bracket');return {off,worst:Math.max(...off.filter(x=>x!=null).map(Math.abs)),mid:lt==null?null:Math.round(lt-(by[n/4]+by[n/4+1])/2),pitch:Math.round(by[2]-by[1]),h:Math.round(br.getBoundingClientRect().height),sh:br.scrollHeight,over:br.scrollHeight>br.clientHeight+2,zoom:(document.querySelector('.zm')||{style:{}}).style.zoom,tr:(document.querySelector('.zm')||{style:{}}).style.transform}}"""
ZIN="""()=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()==='+');if(b)b.click();const v=[...document.querySelectorAll('button,span,b')].find(x=>/^\\d+%$/.test(x.textContent.trim()));return v?parseInt(v.textContent):null}"""
ZCUR="""()=>{const v=[...document.querySelectorAll('button,span,b')].find(x=>/^\\d+%$/.test(x.textContent.trim()));return v?parseInt(v.textContent):null}"""
ZSTEP="""(s)=>{const b=[...document.querySelectorAll('button')].find(x=>x.textContent.trim()===s||(s==='−'&&/^[-–−]$/.test(x.textContent.trim())));if(b)b.click();const v=[...document.querySelectorAll('button,span,b')].find(x=>/^\\d+%$/.test(x.textContent.trim()));return v?parseInt(v.textContent):null}"""
PH=dict(viewport={'width':393,'height':852},device_scale_factor=2,is_mobile=True,has_touch=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[];errs=[]
    def ck(n,ok,info=''):
        if not ok:bad.append(n+(' ['+str(info)[:300]+']' if info!='' else ''))
    def page(kw,q=''):
        pg=b.new_context(**kw).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html'+q);pg.wait_for_timeout(800);return pg
    for q in ('','?zfix=1','?zfix=2'):
        t=f'телефон{q or " (обычный масштаб)"}: ';pg=page(PH,q)
        for n in (16,8,32):
            pg.evaluate(SET,[n,'se']);pg.wait_for_timeout(500);seen=set()
            for target in (50,100,150):
                z=pg.evaluate(ZCUR)
                for step in range(40):
                    if z is None or z==target:break
                    z=pg.evaluate(ZSTEP,'+' if z<target else '−');pg.wait_for_timeout(120)
                if z!=target:continue
                seen.add(z);pg.wait_for_timeout(200);g=pg.evaluate(GEO,n)
                ck(t+f'{n} участников, {z}%: встречи следующих кругов напротив своих пар',g['worst']<=2,[z,g['off'][:6],g['h'],g['sh']])
                if g['mid'] is not None:ck(t+f'{n} участников, {z}%: средняя линия посередине',abs(g['mid'])<=3,[z,g['mid']])
                if n==16 and z==150:ck(t+'16 участников, 150%: сетка выше окна и прокручивается внутри него',g['over'],[g['h'],g['sh']])
            ck(t+f'{n} участников: проверены масштабы 100% и 150%',100 in seen and 150 in seen,sorted(seen))
        # до двух поражений — как было
        pg.evaluate(SET,[16,'de']);pg.wait_for_timeout(500);r=pg.evaluate("()=>({uni:!!document.querySelector('.uni'),n:document.querySelectorAll('.uni .mw').length})");ck(t+'сетка до двух поражений открывается',r['uni'] and r['n']>10,r)
        pg.context.close()
    pg=page(dict(viewport={'width':1280,'height':900}));pg.evaluate(SET,[16,'se']);pg.wait_for_timeout(500);g=pg.evaluate(GEO,16);ck('компьютер: 16 участников — всё напротив своих пар',g['worst']<=2 and (g['mid'] is None or abs(g['mid'])<=3),g);pg.context.close()
    print(('bracket_tall_phone ok' if not bad else 'BRACKET_TALL_PHONE FAIL '+'; '.join(bad)),errs);b.close()
