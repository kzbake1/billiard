# 25.12.2026: Safari отдаёт PNG вместо WebP — логотип, фото игрока, баннер всё равно готовятся; сетка на весь экран до старта не падает. Ожидается «safari_img ok» []
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[]
SAF="const _tb=HTMLCanvasElement.prototype.toBlob;HTMLCanvasElement.prototype.toBlob=function(cb,t,q){return _tb.call(this,cb,t==='image/webp'?'image/png':t,q)};"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
    for saf in (0,1):
        pg=b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:errs.append(str(e)));
        if saf:pg.add_init_script(SAF)
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#home');pg.wait_for_timeout(900)
        r=pg.evaluate("""async()=>{const c=document.createElement('canvas');c.width=1600;c.height=1200;const x=c.getContext('2d');const d=x.createImageData(1600,1200);let s=7;for(let i=0;i<d.data.length;i+=4){s=(s*1103515245+12345)&0x7fffffff;d.data[i]=(i/6400)%255+(s%24);d.data[i+1]=(i%1000)/5;d.data[i+2]=120+(s%30);d.data[i+3]=255}x.putImageData(d,0,0);
          const f=new File([await new Promise(r=>c.toBlob(r,'image/jpeg',.9))],'a.jpg',{type:'image/jpeg'});const o={};
          for(const [k,fn] of [['logo',()=>logoBlob(f)],['photo',()=>pPhotoBlob(f)],['ban',()=>rkBlob(f,1200,300)]])try{const b=await fn();o[k]=[b.type,b.size]}catch(e){o[k]=[String(e),0]}
          S.session=S.clubs[0].id;const g=S.clubs[0];g.logo='';await (async()=>{const dt=new DataTransfer();dt.items.add(f);const i=document.createElement('input');i.type='file';i.dataset.logo=g.id;i.files=dt.files;await logoFile(i)})();o.up=[window.__up&&window.__up[0],window.__up&&window.__up[3].contentType,/club-logo\\/c-1\\/logo\\.webp\\?v=\\d+$/.test(g.logo)];return o}""")
        T=('image/png','image/jpeg','image/jpeg') if saf else ('image/webp',)*3
        for k,t,lim in (('logo',T[0],524288),('photo',T[1],300000),('ban',T[2],524288)):
            if r[k][0]!=t or not 0<r[k][1]<=lim:bad.append((saf,k,r[k]))
        if r['up']!=['club-logo',T[0],True]:bad.append((saf,'up',r['up']))
        for st in ('reg','live'):
            t=pg.evaluate("""st=>{const P=[...Array(4)].map((_,i)=>({id:'g'+i,first:'И'+i,last:'Ф'+i,name:'Ф И'+i}));S.tournaments.length=0;S.tournaments.push({id:'gr1',title:'Проба',clubId:S.clubs[0].id,format:'de',status:st,players:P,results:{},pub:true,date:kzDay(0),bv:4,playoff:'auto'});CUR=undefined;location.hash='g-gr1';render();const g=document.getElementById('app').innerText;location.hash='t-gr1';UI.tmenu='gr1';render();return [g,!!document.querySelector('#app a[href="#g-gr1"]')||document.getElementById('app').innerHTML.includes('#g-gr1')]}""",st)
            if st=='reg' and ('Сетка появится, когда турнир начнётся' not in t[0] or t[1]) or st=='live' and ('Ф0' not in t[0] or not t[1]):bad.append((saf,st,t[0][:200],t[1]))
        pg.close()
    b.close()
print('safari_img ok' if not bad else 'SAFARI_IMG FAIL '+str(bad),errs)
