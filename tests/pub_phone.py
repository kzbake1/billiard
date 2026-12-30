# 26.12.2026: публикация турнира просит телефон, если его нет у клуба; есть телефон — не спрашивает. Ожидается «pub_phone ok» []
import os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__));mock=open(os.path.join(HERE,'mock.js')).read();bad=[];errs=[]
def ck(n,o):
    if not o:bad.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mob in (1,0):
        pg=b.new_context(viewport={'width':393 if mob else 1280,'height':852},is_mobile=bool(mob),has_touch=bool(mob)).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.route('**/supabase-js@*/**',lambda r:r.fulfill(body=mock,content_type='application/javascript'))
        pg.goto('http://localhost:8765/index.html#cabinet');pg.wait_for_timeout(900);pg.fill('#lg-email','club@x.kz');pg.fill('#lg-pass','12345678');pg.press('#lg-pass','Enter');pg.wait_for_timeout(900)
        E=pg.evaluate;W=lambda t=350:pg.wait_for_timeout(t)
        def new(ph):E("ph=>{S.pwOk=true;club(S.session).phone=ph;UI.wiz=null;location.hash='#create';render()}",ph);W();pg.fill('[data-w=title]','Проба');pg.fill('[data-w=race]','4')
        cnt=lambda:E("S.tournaments.filter(t=>t.title==='Проба').length")
        t='телефон: ' if mob else 'компьютер: '
        # 1. нет телефона — просит, не сохраняет; неверный — тоже; верный — сохраняет и пишет в профиль и базу
        new('');ck(t+'поле есть',pg.locator('[data-w=clubPhone]').is_visible());c=cnt();pg.click('[data-act=wSave]');W();ck(t+'без телефона не сохраняет',cnt()==c and 'Введите телефон' in pg.inner_text('#w-pherr'))
        if mob:pg.screenshot(path='/tmp/ud/ph1.png')
        pg.fill('[data-w=clubPhone]','123');pg.click('[data-act=wSave]');W();ck(t+'короткий номер',cnt()==c and 'Проверьте' in pg.inner_text('#w-pherr'))
        pg.fill('[data-w=clubPhone]','+7 700 111 22 33');pg.click('[data-act=wSave]');W(900);ck(t+'сохранил',cnt()==c+1 and E("club(S.session).phone")=='+7 700 111 22 33' and E("CUR.T.pub")!=False);ck(t+'в базе',E("(__DB.club.find(c=>c.id===S.session)||{}).phone")=='+7 700 111 22 33');ck(t+'название не потерял',E("CUR.T.title")=='Проба')
        # 2. телефон есть — поля нет
        E("()=>{UI.wiz=null;location.hash='#create';render()}");W();ck(t+'с телефоном не спрашивает',pg.locator('[data-w=clubPhone]').count()==0)
        # 3. черновик без телефона сохраняется; «Опубликовать» просит телефон
        new('');pg.click('[data-act=wPub]');W();ck(t+'черновик — поля нет',pg.locator('[data-w=clubPhone]').count()==0);pg.click('[data-act=wSave]');W(700);ck(t+'черновик сохранён',E("CUR.T.pub")==False)
        pg.click('[data-act=pubT]');W();ck(t+'окно',pg.locator('#pa-ph').is_visible() and E("CUR.T.pub")==False)
        if mob:pg.screenshot(path='/tmp/ud/ph2.png')
        pg.click('[data-act=phAskSave]');W();ck(t+'пустой в окне','Введите телефон' in pg.inner_text('#pa-err'));pg.fill('#pa-ph','87001112233');pg.click('[data-act=phAskSave]');W(700);ck(t+'опубликован',E("CUR.T.pub")==True and E("club(S.session).phone")=='87001112233')
        # 4. уже опубликован без телефона — подсказка владельцу, гостю её нет
        E("()=>{club(S.session).phone='';render()}");W();ck(t+'подсказка',pg.locator('[data-act=phAsk]').count()==1 and pg.locator('[data-act=pubT]').count()==0)
        if mob:pg.screenshot(path='/tmp/ud/ph3.png')
        pg.click('[data-act=phAsk]');W();pg.fill('#pa-ph','+7 700 000 11 22');pg.click('[data-act=phAskSave]');W(700);ck(t+'подсказка ушла',pg.locator('[data-act=phAsk]').count()==0)
        E("()=>{club(S.session).phone='';const s=S.session;S.session=null;render();window.__s=s}");W();ck(t+'гость не видит',pg.locator('[data-act=phAsk]').count()==0);E("()=>{S.session=__s;render()}")
        # 5. «Изменить» → включили публикацию черновика без телефона
        E("()=>{CUR.T.pub=false;render()}");pg.click('[data-act=editT]');W();pg.click('[data-act=ePub]');W();pg.click('[data-act=saveT]');W(600);ck(t+'через «Изменить» тоже просит',pg.locator('#pa-ph').is_visible() and E("CUR.T.pub")==False)
        # 6. телефон организатора у турнира — достаточно
        new('');E("()=>{UI.wiz.orgPhone='+7 700 555 66 77';render()}");c=cnt();pg.click('[data-act=wSave]');W(600);ck(t+'хватает телефона организатора',cnt()==c+1)
        # 7. встреча двух игроков — не спрашивает
        E("()=>{UI.wiz=newWiz();UI.wiz.match=true;location.hash='#create';render()}");W();ck(t+'встреча — не спрашивает',pg.locator('[data-w=clubPhone]').count()==0)
        pg.close()
    b.close()
print('pub_phone ok' if not bad else 'PUB_PHONE FAIL '+'; '.join(bad),errs)
