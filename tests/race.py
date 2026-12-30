# 30.12.2026: «Игра до побед» в новом турнире — из прошлого турнира клуба; турниров не было — просит вписать. Ожидается «race ok» []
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
        E=pg.evaluate;W=lambda t=300:pg.wait_for_timeout(t);t='телефон: ' if mob else 'компьютер: '
        def new():E("()=>{S.pwOk=true;club(S.session).phone='87001112233';UI.wiz=null;location.hash='#cabinet';location.hash='#create';render()}");W();pg.fill('[data-w=title]','Проба')
        val=lambda:pg.input_value('[data-w=race]');save=lambda:(pg.click('[data-act=wSave]'),W(700))
        cnt=lambda:E("S.tournaments.length")
        E("()=>{S.tournaments=S.tournaments.filter(t=>t.clubId!==S.session)}");new();c=cnt()
        ck(t+'первый турнир — пусто',val()=='');save();ck(t+'пустое не сохраняет',cnt()==c and 'до скольких побед' in pg.inner_text('#w-rcerr'))
        pg.fill('[data-w=race]','99');save();ck(t+'99 не принимает',cnt()==c)
        pg.fill('[data-w=race]','2');save();ck(t+'сохранил 2',cnt()==c+1 and E("CUR.T.raceTo")==2)
        new();ck(t+'подставил 2',val()=='2' and 'прошлом турнире: до 2' in pg.inner_text('#w-racef'));
        if mob:pg.screenshot(path='/tmp/race.png',full_page=True)
        E("render()");W();ck(t+'после перерисовки 2',val()=='2');save();ck(t+'без правки — 2',E("CUR.T.raceTo")==2)
        new();pg.fill('[data-w=race]','3');pg.click('[data-act=wPub]');W();ck(t+'своё число держится',val()=='3');save();ck(t+'сохранил 3',E("CUR.T.raceTo")==3)
        new();ck(t+'теперь 3',val()=='3');ds=[x for x in E("DISC") if 'продолжением' in x.lower()][0]
        pg.select_option('[data-w=disc]',ds);W();ck(t+'с продолжением — пусто',val()=='' and 'шаров' in pg.inner_text('#w-racef'))
        pg.fill('[data-w=race]','60');save();ck(t+'до 60 шаров',E("CUR.T.raceTo")==60)
        new();ck(t+'обычный не взял шары',val()=='3');pg.select_option('[data-w=disc]',ds);W();ck(t+'шары из прошлого',val()=='60')
        pg.select_option('[data-w=disc]','Московская пирамида');W();ck(t+'вернулось 3',val()=='3')
        pg.fill('[data-w=race]','');save();ck(t+'стёр — просит','до скольких побед' in pg.inner_text('#w-rcerr'))
        E("()=>{UI.wiz=newWiz();UI.wiz.match=true;render()}");W();ck(t+'встреча — своё поле',pg.locator('[data-w=mRace]').count()==1 and pg.locator('#w-racef').count()==0)
    b.close()
print('race ok' if not bad and not errs else 'RACE FAIL',bad,errs)
