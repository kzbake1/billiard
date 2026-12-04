# Защита страницы (CSP из vercel.json): обходим главные экраны гостем, клубом и админом — нарушений быть не должно
import json,subprocess,socket,time
from playwright.sync_api import sync_playwright
def up():
    try:socket.create_connection(('127.0.0.1',8765),timeout=1).close();return
    except OSError:subprocess.Popen('cd /home/claude/site_t && setsid python3 -m http.server 8765 >/dev/null 2>&1 &',shell=True);time.sleep(1.5)
up()
mock=open('/home/claude/site/tests/mock.js').read()
csp=[x['value'] for h in json.load(open('/home/claude/site/vercel.json'))['headers'] for x in h['headers'] if x['key']=='Content-Security-Policy'][0]
assert "default-src 'self'" in csp
def main(r):
    resp=r.fetch();h=dict(resp.headers);h['content-security-policy']=csp;r.fulfill(response=resp,headers=h)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=[]
    for vw in [(1280,900),(393,852)]:
        pg=b.new_context(viewport={'width':vw[0],'height':vw[1]}).new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script("window.__csp=[];document.addEventListener('securitypolicyviolation',e=>window.__csp.push(e.violatedDirective+' '+e.blockedURI))")
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.route('http://localhost:8765/index.html*',main);pg.route('http://localhost:8765/',main)
        pg.goto('http://localhost:8765/index.html');pg.wait_for_timeout(1200)
        for hsh in ['#tournaments','#clubs','#coaches','#price','#login']:
            pg.evaluate(f"location.hash='{hsh}'");pg.wait_for_timeout(400)
        pg.evaluate("(async()=>{await sb.auth.signInWithPassword({email:'club@x.kz',password:'12345678'});await loadSession();location.hash='#cabinet'})()");pg.wait_for_timeout(700)
        pg.evaluate("location.hash='#create'");pg.wait_for_timeout(500)
        pg.evaluate("(async()=>{await A.logout();await sb.auth.signInWithPassword({email:'admin@x.kz',password:'12345678'});await loadSession();location.hash='#admin'})()");pg.wait_for_timeout(900)
        for hsh in ['#admin/clubs','#admin/pays','#admin/money','#admin/ads','#admin/coaches']:
            pg.evaluate(f"location.hash='{hsh}'");pg.wait_for_timeout(500)
        v=pg.evaluate('window.__csp');hdr=pg.evaluate("document.querySelector('a.logo img')?document.querySelector('a.logo img').naturalWidth:1")
        bad+= [x for x in v if 'jsdelivr' not in x]+errs+([] if hdr else ['logo not loaded'])
    print('csp ok' if not bad else 'CSP FAIL '+str(bad[:10]))
