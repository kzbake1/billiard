# Разводка нижней сетки в плей-офф (32-16): новые турниры (po2) — как у Tournament Service, старые — прежняя. Ожидается «po2 ok».
from playwright.sync_api import sync_playwright
mock=open('/home/claude/site/tests/mock.js').read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_context().new_page()
    pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
    pg.goto('file:///home/claude/site_t/index.html');pg.wait_for_timeout(900)
    get=lambda po2:pg.evaluate("""(po2)=>{const P=[...Array(32)].map((_,i)=>({id:'p'+i,name:'И'+i,first:'И',last:'И'+i,no:i+1}));
      const T={id:'x'+po2,clubId:'c-1',title:'Т',format:'de',playoff:16,raceTo:2,status:'live',drawn:true,date:'2026-11-28',players:P,results:{},pub:true,po2:po2||undefined};
      const f=flow(T);return [33,34,35,36,37,38,39,40].map(n=>f.w[n]).join(',')}""",po2)
    old,new=get(0),get(1)
    ok=old=='42,41,44,43,46,45,48,47' and new=='44,43,42,41,48,47,46,45'
    print(('po2 ok' if ok else 'PO2 FAIL'),old,'|',new)
