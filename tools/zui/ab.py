# Сравнение «до/после» по картинке: 126 экранов на двух сборках, целая страница, три ширины (--w=d|t|m).
# 8766 — сборка «до» (копия прежнего index.html без integrity), 8765 — тестовая копия «после» (tests/mkcopy.sh).
# Отличия остаются в папке ab рядом со скриптом; пусто = сборки выглядят одинаково.
import sys,os,json,importlib.util
sys.argv=[sys.argv[0]]+[a for a in sys.argv[1:] if a.startswith('--w=') or a.startswith('--only=')]
W=[a[4:] for a in sys.argv[1:] if a.startswith('--w=')];ONLY=[a[7:] for a in sys.argv[1:] if a.startswith('--only=')]
src=open('/home/claude/site/tests/visual.py').read()
head=src[:src.index('SCREENS = [')]
ns={'__file__':'/home/claude/site/tests/visual.py'};sys_argv=sys.argv;sys.argv=['x'];exec(head,ns);sys.argv=sys_argv
INIT,CSS,FIX,mock=ns['INIT'],ns['CSS'],ns['FIX'],ns['mock']
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops
FIX2=r"""
(()=>{const cid=S.session||((S.clubs||[])[0]||{}).id||'c-1';const t1=S.tournaments.find(t=>t.id==='vt1');const P=n=>t1.players.slice(0,n).map(p=>Object.assign({},p));
 const base={clubId:cid,discipline:'Свободная пирамида',po2:1,bv:2,raceTo:3,pub:true,city:'Алматы',results:{}};
 const g=Object.assign({},base,{id:'vt4',title:'Группы декабрь',format:'gp',playoff:'auto',status:'live',drawn:true,date:'2026-12-01',players:P(12),groups:{count:4,advance:2}});try{simulate(g,7)}catch(e){}
 const r=Object.assign({},base,{id:'vt5',title:'Круговой турнир',format:'rr',status:'live',drawn:true,date:'2026-12-01',players:P(6)});try{simulate(r,5)}catch(e){}
 const d=Object.assign({},base,{id:'vt6',title:'Черновик',format:'se',status:'reg',drawn:false,pub:false,date:'2026-12-09',players:P(3)});
 S.tournaments=S.tournaments.filter(t=>!/^vt[456]/.test(t.id)).concat([g,r,d]);
 try{if(!(S.coaches||[]).length)S.coaches=[coClean({id:'k1',club_id:cid,hidden:false,data:{name:'Серик Ахметов',city:'Алматы',exp:12,ind:true,grp:true,price:8000,about:'Тренер по русскому бильярду',rank:'МС',wa:'77000000000',students:[{id:'v0',name:'Сейткали Айдан',rank:'КМС',city:'Алматы'}]}})]}catch(e){}
 render()})()
"""
def L(h,*more):return ["location.hash='%s';scrollTo(0,0)"%h]+list(more)
def TB(id,tab,*more):return ["location.hash='#t-%s'"%id,"UI.tab['%s']='%s';render();scrollTo(0,0)"%(id,tab)]+list(more)
S=[]
for n,h in [('home','#home'),('clubs','#clubs'),('coaches','#coaches'),('rating','#rating'),('cal','#calendar'),('price','#price'),('schet','#schet'),('reset','#reset'),('create','#create'),('cabinet','#cabinet'),('nohash','#zzz'),('t404','#t-nope'),('p404','#p-nope'),('c404','#c-nope'),('co404','#co-nope'),('admin','#admin')]:S.append((n,None,L(h)))
S+= [('club',None,["location.hash='#c-'+S.clubs[0].id;scrollTo(0,0)"]),('coach',None,["location.hash='#co-'+((S.coaches||[])[0]||{}).id;scrollTo(0,0)"]),
 ('player',None,L('#p-v0')),('player5',None,L('#p-v5')),
 ('homeall',None,L('#home',"(document.querySelector('[data-act=hAll],[data-act=homeAll],.hm-more button,.hm-more a')||{click(){}}).click()")),
 ('search',None,L('#home',"(()=>{const i=document.querySelector('input[type=search],.hm-s input,input.search');if(i){i.focus();i.value='Сей';i.dispatchEvent(new Event('input',{bubbles:true}))}})()")),
 ('tablo',None,L('#tablo-vt1')),('tablo0',None,L('#tablo')),('gonly',None,L('#g-vt1')),('sonly',None,L('#s-vt1')),
 ('schetplay',None,L('#schet',"(document.querySelector('[data-act=ctStart]')||{click(){}}).click()")),
 ('rtfull',None,L('#rating',"UI.rtFull=1;render()"))]
for id in ('vt1','vt2','vt3','vt4','vt5'):
    for tab in ('grid','people','sheet','result','tables','stages','about'):
        S.append((f'g_{id}_{tab}',None,TB(id,tab)));
        if tab in('grid','people','tables','sheet'):S.append((f'o_{id}_{tab}','club',TB(id,tab)))
S+= [('draft_guest',None,L('#t-vt6')),('draft_own','club',L('#t-vt6')),
 ('menu','club',TB('vt1','grid',"(document.querySelector('.zdots,.dots')||{click(){}}).click()")),
 ('del','club',TB('vt3','people',"(document.querySelector('[data-act=askDel]')||{click(){}}).click()")),
 ('edit','club',TB('vt3','people',"(document.querySelector('.th-ed,[data-act=editT]')||{click(){}}).click()")),
 ('pult','club',L('#pult-vt1'))]
for k in ('t','p','m','a','i','z'):S.append((f'cab_{k}','club',["location.hash='#cabinet';UI.cabTab='%s';render();scrollTo(0,0)"%k]))
S+= [('cab_newt','club',["location.hash='#cabinet';UI.cabTab='t';render()","document.querySelector('[data-act=newT]').click()"]),
 ('create_c','club',L('#create')),('home_c','club',L('#home')),('acc','club',L('#home',"document.querySelector('header .acc').click()")),
 ('club_c','club',["location.hash='#c-'+S.session;scrollTo(0,0)"]),('price_c','club',L('#price')),
 ('adm','admin',L('#admin')),('adm_p','admin',L('#admin/players')),('adm_home','admin',L('#home')),('adm_cab','admin',L('#cabinet'))]
exec('SCREENS = ['+src.split('SCREENS = [',1)[1].split('\nVIEWS',1)[0],ns)
S+=[('v_'+n,w,st) for n,w,st in ns['SCREENS']]
VIEWS=[('d',{'width':1280,'height':900},1,False),('t',{'width':820,'height':1100},1,False),('m',{'width':393,'height':852},2,True)]
if W:VIEWS=[v for v in VIEWS if v[0] in W]
if ONLY:S=[s for s in S if any(o in s[0] for o in ONLY)]
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ab');os.makedirs(OUT,exist_ok=True);res=[];errs=[]
def opn(br,port,vp,dsf,mob,who):
    ctx=br.new_context(viewport=vp,device_scale_factor=dsf,is_mobile=mob,has_touch=mob,locale='ru-RU',timezone_id='Asia/Almaty');ctx.add_init_script(INIT)
    pg=ctx.new_page();pg._er=[];pg.on('pageerror',lambda e:pg._er.append(str(e)[:200]))
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.route('**/functions/v1/admin',lambda r:r.fulfill(body=json.dumps({'clubs':[{'id':'c-1','name':'БК «Пирамида»','city':'Алматы','email':'club@x.kz','created_at':'2026-11-20T10:00:00Z','tables':8}]}),content_type='application/json'))
    U=f'http://localhost:{port}/index.html'
    if who:
        pg.goto(U+'#cabinet');pg.wait_for_timeout(800);pg.fill('#lg-email',who+'@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(1100);pg.evaluate("S.pwOk=true")
    else:pg.goto(U);pg.wait_for_timeout(800)
    pg.add_style_tag(content=CSS);pg.evaluate(FIX);pg.wait_for_timeout(250);pg.evaluate(FIX2);pg.wait_for_timeout(250)
    return ctx,pg
def shot(pg,steps,path,media=None):
    pg._er.clear()
    try:pg.keyboard.press('Escape');pg.evaluate("window.__zErr=0;try{closeModal()}catch(e){};document.querySelectorAll('.modal-bg,.ov,.modal').forEach(x=>x.remove());UI.rtFull=0;location.hash='#zzreset'")
    except Exception as e:pass
    pg.wait_for_timeout(120)
    for js in steps:
        try:pg.evaluate(js)
        except Exception as e:pg._er.append('step: '+str(e)[:160])
        pg.wait_for_timeout(260)
    pg.mouse.move(0,0);pg.wait_for_timeout(150)
    if media:pg.emulate_media(media=media);pg.wait_for_timeout(120)
    pg.screenshot(path=path,full_page=True)
    if media:pg.emulate_media(media='screen')
    info=pg.evaluate("({z:document.body.classList.contains('z'),len:document.getElementById('app').innerText.length,ze:window.__zErr||0,h:location.hash})")
    return list(pg._er),info
def diff(a,b):
    A,B=Image.open(a).convert('RGB'),Image.open(b).convert('RGB')
    if A.size!=B.size:return 1.0,('size',A.size,B.size)
    d=ImageChops.difference(A,B).convert('L').point(lambda v:255 if v>24 else 0);bb=d.getbbox()
    if not bb:return 0.0,None
    return sum(1 for v in d.getdata() if v)/(A.size[0]*A.size[1]),bb
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--font-render-hinting=none','--disable-lcd-text'],env={'LANG':'ru_RU.UTF-8','LC_ALL':'ru_RU.UTF-8','TZ':'Asia/Almaty'})
    for vk,vp,dsf,mob in VIEWS:
        for who in (None,'club','admin'):
            todo=[x for x in S if x[1]==who]
            if not todo:continue
            ca,pa=opn(br,8766,vp,dsf,mob,who);cb,pb=opn(br,8765,vp,dsf,mob,who)
            for name,_,steps in todo:
                for media in ([None,'print'] if (name.startswith('g_vt2') or name.startswith('o_vt1')) and vk=='d' else [None]):
                    tag=f'{name}_{vk}'+('_print' if media else '');a=f'{OUT}/{tag}_A.png';b=f'{OUT}/{tag}_B.png'
                    try:
                        ea,ia=shot(pa,steps,a,media);eb,ib=shot(pb,steps,b,media)
                    except Exception as e:
                        errs.append(f'{tag}: {str(e)[:200]}');continue
                    r,bb=diff(a,b)
                    if eb or ib['ze']:errs.append(f'{tag}: после — {eb} zErr={ib["ze"]} | до — {ea}')
                    if r>0.0005 or ia!=ib:res.append(f'{tag}: {r*100:.2f}% {bb} до={ia} после={ib}')
                    else:os.remove(a);os.remove(b)
                    print('.',end='',flush=True)
            ca.close();cb.close()
    br.close()
print()
print('экранов',len(S),'× ширин',len(VIEWS));print('ОТЛИЧИЯ',len(res));[print(' ',x) for x in res];print('ОШИБКИ',len(errs));[print(' ',x) for x in errs]
