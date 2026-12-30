# 30.12.2026: первый вход клуба — турниров нет. Ожидается «newclub ok» []
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[];errs=[]
def ck(n,o):
    if not o:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mob in (1,0):
        pg=b.new_context(viewport={'width':393 if mob else 1280,'height':852},is_mobile=bool(mob),has_touch=bool(mob)).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'));pg.route('**/*youtube*/**',lambda r:r.abort())
        pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(900);pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(900)
        E=pg.evaluate;W=lambda t=350:pg.wait_for_timeout(t);t='телефон: ' if mob else 'компьютер: '
        E("()=>{S.pwOk=true;S.tournaments=S.tournaments.filter(t=>t.clubId!==S.session);club(S.session).phone='';UI.cabTab='t';render()}");W()
        x=pg.inner_text('#app');ck(t+'экран','Создайте первый турнир' in x and 'Укажите телефон клуба' in x and 'Что дальше' in x and 'Турниров пока нет' not in x)
        ck(t+'ширина',E("document.documentElement.scrollWidth-document.documentElement.clientWidth")<=0);ck(t+'обложка',E("document.querySelector('.ne-v img').naturalWidth")>0);pg.screenshot(path=f'/tmp/new_{mob}.png',full_page=True)
        pg.click('.ne-v');W();ck(t+'урок 1','Как создать турнир' in pg.inner_text('#modal'));E('closeModal()')
        pg.locator('.ne-g a').nth(1).click();W();ck(t+'урок 3','Жеребьёвка и сетка' in pg.inner_text('#modal'));E('closeModal()')
        pg.click('.ne-ph .z-btn');W();ck(t+'поле телефона',E("document.activeElement.id")=='cl-phone');pg.fill('#cl-phone','87001112233');pg.click('[data-act=saveClub]');W(700);ck(t+'сохранил',E("club(S.session).phone")=='87001112233')
        E("()=>{UI.cabTab='t';render()}");W();ck(t+'строка ушла',pg.locator('.ne-ph').count()==0)
        pg.click('.ne .z-btn');W();ck(t+'форма',pg.locator('[data-w=title]').is_visible());pg.fill('[data-w=title]','Первый');pg.fill('[data-w=race]','2');pg.click('[data-act=wSave]');W(700)
        E("()=>{UI.cabTab='t';location.hash='#cabinet';render()}");W();ck(t+'после турнира — список',pg.locator('.ne').count()==0 and 'Первый' in pg.inner_text('#app'))
    b.close()
print('newclub ok' if not bad and not errs else 'NEW FAIL',bad,errs)
