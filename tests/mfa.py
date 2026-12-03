# Вход админа с кодом из приложения (2FA): подключение по QR, неверный код, верный код, повторный вход — только код
from playwright.sync_api import sync_playwright
import sys
mock=open('/home/claude/site/tests/mock.js').read()
shots='--shots' in sys.argv
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');res=[]
    for vw,nm in [((1280,900),'pc'),((393,852),'tel')]:
        ctx=b.new_context(viewport={'width':vw[0],'height':vw[1]},device_scale_factor=2 if nm=='tel' else 1);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.add_init_script('window.MOCK_MFA=true')
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('file:///home/claude/site_t/index.html#admin');pg.wait_for_timeout(900)
        pg.fill('#lg-email','admin@x.kz');pg.fill('#lg-pass','12345678');pg.click('[data-act=login]');pg.wait_for_timeout(500)
        st=[]
        st.append(pg.locator('img.mfa-qr').count()==1 and pg.locator('.adm-tabs').count()==0)
        if shots:pg.screenshot(path=f'/tmp/mfa_{nm}_1.png',full_page=True)
        pg.fill('#mfa-code','111111');pg.click('[data-act=mfaGo]');pg.wait_for_timeout(300)
        st.append('не подошёл' in pg.inner_text('#mfa-err') and pg.locator('.adm-tabs').count()==0)
        pg.fill('#mfa-code','123456');pg.keyboard.press('Enter');pg.wait_for_timeout(700)
        st.append(pg.locator('.adm-tabs').count()==1)
        pg.evaluate("A.logout()");pg.wait_for_timeout(400);pg.evaluate("location.hash='#admin'");pg.wait_for_timeout(300)
        pg.fill('#lg-email','admin@x.kz');pg.fill('#lg-pass','12345678');pg.click('[data-act=login]');pg.wait_for_timeout(500)
        st.append(pg.locator('img.mfa-qr').count()==0 and pg.locator('#mfa-code').count()==1 and pg.locator('.adm-tabs').count()==0)
        if shots:pg.screenshot(path=f'/tmp/mfa_{nm}_2.png',full_page=True)
        pg.fill('#mfa-code','123456');pg.click('[data-act=mfaGo]');pg.wait_for_timeout(700)
        st.append(pg.locator('.adm-tabs').count()==1)
        # клуб входит как раньше, без кода
        pg.evaluate("A.logout()");pg.wait_for_timeout(300);pg.evaluate("location.hash='#login'");pg.wait_for_timeout(300)
        ok_club=pg.evaluate("(async()=>{await sb.auth.signInWithPassword({email:'club@x.kz',password:'12345678'});await loadSession();return !!S.session&&!S.mfa})()")
        st.append(ok_club)
        res.append((nm,st,errs))
    print('mfa ok' if all(all(s) and not e for _,s,e in res) else 'MFA FAIL '+str(res))
