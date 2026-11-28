# Зум сетки: все форматы × экраны × масштабы × щипок × поворот × вкладки. Проверяем, что ни одна карточка не обрезана и до каждой можно докрутить.
from playwright.sync_api import sync_playwright
import sys,json
mock=open('/home/claude/site/tests/mock.js').read()
F=sys.argv[1] if len(sys.argv)>1 else '/home/claude/site_t/index.html'
CASES=[('se',8,0),('se',16,0),('se',32,0),('se',64,0),('se',12,0),('de',16,8),('de',32,16),('de',32,8),('de',64,16),('de',64,32),('de',16,4),('de',24,8),('rr',6,0)]
VIEW=[('mob',393,852,True),('land',852,393,True),('desk',1280,800,False)]
CHECK="""()=>{const out=[];document.querySelectorAll('.zm').forEach(e=>{const sc=e.closest('.uni,.bracket')||e.parentElement;const sr=sc.getBoundingClientRect();
  const bl=parseFloat(getComputedStyle(sc).borderLeftWidth)||0,bt=parseFloat(getComputedStyle(sc).borderTopWidth)||0;
  e.querySelectorAll('.m').forEach(m=>{const r=m.getBoundingClientRect();if(!r.width)return;
    const x0=r.left-sr.left-bl+sc.scrollLeft,x1=x0+r.width,y0=r.top-sr.top-bt+sc.scrollTop,y1=y0+r.height;
    for(let a=m.parentElement;a&&a!==sc;a=a.parentElement){const cs=getComputedStyle(a);if(cs.overflowX!=='visible'||cs.overflowY!=='visible'){const ar=a.getBoundingClientRect();if(r.left<ar.left-1||r.right>ar.right+1||r.top<ar.top-1||r.bottom>ar.bottom+1){out.push(['clip',m.closest('.mw')?m.closest('.mw').dataset.no:'?',a.className]);break}}}
    if(x0<-1||x1>sc.scrollWidth+1||y0<-1||y1>sc.scrollHeight+1)out.push([m.closest('.mw')?m.closest('.mw').dataset.no:'?',Math.round(x0),Math.round(x1),sc.scrollWidth,Math.round(y0),Math.round(y1),sc.scrollHeight])});
  // карточки не перекрывают друг друга
  const R=[...e.querySelectorAll('.m')].map(m=>m.getBoundingClientRect()).filter(r=>r.width);for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++){const a=R[i],b=R[j];if(a.left<b.right-2&&b.left<a.right-2&&a.top<b.bottom-2&&b.top<a.bottom-2){out.push(['overlap',i,j]);break}}
  // линия середины совпадает с центром слота финала
  const ln=e.querySelector(':scope>.bk-mid');if(ln){const rs=e.querySelectorAll('.round'),fin=rs[rs.length-1],sl=fin.querySelector('.slot').getBoundingClientRect(),lr=ln.getBoundingClientRect();if(Math.abs((lr.top+lr.height/2)-(sl.top+sl.height/2))>2*ZOOM+1)out.push(['mid',Math.round(lr.top),Math.round(sl.top+sl.height/2)])}
});return out}"""
PINCH="""async([k,fx,fy])=>{const sc=document.querySelector('.uni')||document.querySelector('.bracket');if(!sc||!sc.querySelector('.zm'))return {z:ZOOM,dx:0,dy:0,tr:'',skip:1};const el=sc.querySelector('.zm');const sr=sc.getBoundingClientRect();
  const cx=sr.left+sr.width*fx,cy=Math.max(sr.top,0)+Math.min(sr.height,innerHeight-Math.max(sr.top,0))*fy;
  const hit=document.elementFromPoint(cx,cy);const T=(id,x,y)=>new Touch({identifier:id,target:hit||el,clientX:x,clientY:y});
  const fire=(t,ts,ch)=>(hit||el).dispatchEvent(new TouchEvent(t,{touches:ts,targetTouches:ts,changedTouches:ch||ts,bubbles:true,cancelable:true}));
  // точка сетки под пальцами — в собственных px сетки
  const er=el.getBoundingClientRect(),lx=(cx-er.left)/ZOOM,ly=(cy-er.top)/ZOOM;
  fire('touchstart',[T(1,cx-60,cy),T(2,cx+60,cy)]);for(let i=1;i<=10;i++){const d=60*(1+(k-1)*i/10);fire('touchmove',[T(1,cx-d,cy),T(2,cx+d,cy)]);await new Promise(z=>setTimeout(z,16))}
  fire('touchend',[],[T(1,cx,cy),T(2,cx,cy)]);await new Promise(z=>setTimeout(z,250));
  const e2=el.getBoundingClientRect();let dx=Math.round(e2.left+lx*ZOOM-cx),dy=Math.round(e2.top+ly*ZOOM-cy);
  // упёрлись в край прокрутки — сдвиг неизбежен, это не ошибка
  const xl=sc.scrollLeft<=0||sc.scrollLeft>=sc.scrollWidth-sc.clientWidth-1,vs=sc.scrollHeight>sc.clientHeight+2,yl=vs?(sc.scrollTop<=0||sc.scrollTop>=sc.scrollHeight-sc.clientHeight-1):(scrollY<=0||scrollY>=document.documentElement.scrollHeight-innerHeight-1);
  if(xl)dx=0;if(yl)dy=0;return {z:ZOOM,dx,dy,tr:el.style.transform}}"""
bad=0;tot=0
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for vn,w,h,mob in VIEW:
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('file://'+F);pg.wait_for_timeout(900)
    for fmt,n,po in CASES:
      pg.evaluate("""([fmt,n,po])=>{save=()=>{};try{localStorage.setItem('kb-zoom',1)}catch(e){};ZOOM=1;S.tournaments=S.tournaments.filter(t=>t.id!=='z1');const P=[...Array(n)].map((_,i)=>({id:'p'+i,name:'Игрок Длиннаяфамилия '+i,first:'И',last:'Игрок'+i,no:i+1}));
        const T={id:'z1',clubId:'c-1',title:'Зум',format:fmt,raceTo:2,status:'live',drawn:true,pub:true,po2:1,bv:2,date:'2026-11-28',players:P,results:{},discipline:'Свободная пирамида'};if(fmt==='de'){T.playoff=po}S.tournaments.push(T);UI.tab=UI.tab||{};UI.tab.z1='grid';go('t-z1');render()}""",[fmt,n,po])
      pg.wait_for_timeout(450)
      res={}
      for z in [1,0.4,0.7,1.5,1]:
        pg.evaluate(f"setZoom({z})");pg.wait_for_timeout(120);r=pg.evaluate(CHECK);tot+=1
        if r:res[z]=r[:3];bad+=1
      if mob:
        for k,fx,fy in [(0.5,.5,.4),(2.2,.3,.6),(0.8,.8,.3)]:
          r=pg.evaluate(PINCH,[k,fx,fy]);c=pg.evaluate(CHECK);tot+=1
          if abs(r['dx'])>3 or abs(r['dy'])>3 or c or r['tr']:res['pinch%s'%k]=[r,c[:2]];bad+=1
        # поворот
        pg.set_viewport_size({'width':h,'height':w});pg.wait_for_timeout(500);c=pg.evaluate(CHECK);tot+=1
        if c:res['rot']=c[:2];bad+=1
        pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(500);c=pg.evaluate(CHECK);tot+=1
        if c:res['rot2']=c[:2];bad+=1
      # смена вкладок
      pg.evaluate("setZoom(.6)");pg.evaluate("()=>{UI.tab.z1='people';render()}");pg.wait_for_timeout(150);pg.evaluate("()=>{UI.tab.z1='grid';render()}");pg.wait_for_timeout(350)
      z=pg.evaluate("[ZOOM,(document.querySelector('.zm')||{}).style&&document.querySelector('.zm').style.zoom]");c=pg.evaluate(CHECK);tot+=1
      if pg.evaluate("!!document.querySelector('.zm')") and (c or str(z[1])!='0.6'):res['tabs']=[z,c[:2]];bad+=1
      print(vn,fmt,n,po,'OK' if not res else json.dumps(res,ensure_ascii=False)[:500])
    if errs:print('ERRS',errs[:3]);bad+=1
  print('zoom',('ok' if not bad else 'FAIL %d'%bad),tot)
