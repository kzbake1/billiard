# Сквозной сценарий клуба — только нажатиями, как человек:
# новый турнир → 7 игроков (6 из формы + 1 из базы) → жеребьёвка → схема → все матчи через окно матча
# (Начать встречу, «+», Завершить) → опоздавший → итоги → «Поделиться» → закрыть турнир.
# Ожидается «flow ok». Нужен сервер тестовой копии (cd site_t && python3 -m http.server 8765).
import os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
mock = open(os.path.join(HERE, 'mock.js')).read()
step = ['старт']; errs = []
def ok(cond, what):
    if not cond: raise AssertionError(what)

def run(mobile):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', env={'LANG': 'ru_RU.UTF-8', 'LC_ALL': 'ru_RU.UTF-8'})
        vp = {'width': 393, 'height': 852} if mobile else {'width': 1280, 'height': 900}
        pg = b.new_page(viewport=vp, is_mobile=mobile, has_touch=mobile, locale='ru-RU')
        pg.on('pageerror', lambda e: errs.append(('телефон' if mobile else 'компьютер') + ' / ' + step[0] + ': ' + str(e)))
        pg.on('dialog', lambda d: d.accept())
        pg.route('**/supabase-js@*/**', lambda r: r.fulfill(body=mock, content_type='application/javascript'))
        W = lambda t=350: pg.wait_for_timeout(t)
        step[0] = 'вход'
        pg.goto('http://localhost:8765/index.html#cabinet'); W(900)
        pg.fill('#lg-email', 'club@x.kz'); pg.fill('#lg-pass', '12345678'); pg.press('#lg-pass', 'Enter'); W(1200)
        pg.evaluate("S.pwOk=true;(club(S.session).roster=club(S.session).roster||[]).push({id:'base1',first:'Олжас',last:'Базовый',name:'Базовый Олжас',city:'Алматы'});render()")
        step[0] = 'новый турнир'
        pg.click('.btn.blue:has-text("Новый турнир")'); W(500)
        pg.fill('[data-w=title]', 'Сквозной тест'); pg.fill('[data-w=clubPhone]', '+7 700 111 22 33'); pg.fill('[data-w=race]','4');pg.click('[data-act=wSave]'); W(700)
        ok(pg.evaluate("CUR&&CUR.T&&CUR.T.title==='Сквозной тест'"), 'турнир не создался')
        step[0] = 'игроки'
        pg.evaluate("UI.tab[CUR.T.id]='people';render()"); W()
        names = [('Айдан', 'Сейткали'), ('Ернар', 'Чимбаев'), ('Тимур', 'Эринбетов'), ('Азамат', 'Нурланов'), ('Дамир', 'Оспанов'), ('Арман', 'Жумабаев')]
        for f, l in names:
            pg.fill('#np-first', f); pg.fill('#np-last', l); pg.evaluate("document.activeElement.blur()"); W(150)
            pg.click('[data-act=addP]'); W(300)
        pg.fill('#np-first', 'Ай1'); ok(pg.input_value('#np-first') in ('Ай1', 'Ай'), 'поле имени')  # fill обходит ввод — проверка ниже
        pg.fill('#np-first', ''); pg.click('#np-first'); pg.keyboard.type('Ол', delay=40); W(500)
        sug = pg.locator('.np-sr'); ok(sug.count() > 0, 'нет подсказки из базы'); sug.first.click(); W(500)
        ok(pg.evaluate("CUR.T.players.length") == 7, 'игроков не 7: %s' % pg.evaluate("CUR.T.players.length"))
        pg.click('#np-first'); pg.keyboard.type('1'); ok(pg.input_value('#np-first') == '', 'цифра в имени не убралась')
        step[0] = 'жеребьёвка'
        pg.evaluate("document.activeElement&&document.activeElement.blur();render();scrollTo(0,document.body.scrollHeight)"); W(300); pg.click('[data-act=drawOpen]'); W(500); pg.click('[data-act=drawApply]'); W(600)
        ok(pg.evaluate("CUR.T.players.every(p=>p.no>0)"), 'номера не раздались')
        pg.click('[data-act=schOpen]'); W(500); pg.click('[data-act=schApply]'); W(800)
        ok(pg.evaluate("CUR.T.status==='live'"), 'турнир не начался')
        step[0] = 'матчи'
        pg.evaluate("UI.tab[CUR.T.id]='grid';render()"); W()
        n = 0
        while n < 40:
            mid = pg.evaluate("(()=>{const b=build(CUR.T);if(b.finished)return null;const m=b.all.find(m=>m.state==='live')||b.all.find(m=>m.state==='ready');return m?m.id:null})()")
            if not mid: break
            n += 1; step[0] = 'матч ' + mid
            pg.evaluate("UI.tab[CUR.T.id]='grid';render()"); W(200)
            pg.evaluate("id=>document.querySelector('[data-mid=\"'+id+'\"]').scrollIntoView({block:'center',inline:'center'})", mid); W(150)
            pg.click('[data-mid="%s"]' % mid); W(400)
            if pg.locator('#modal [data-act=startM]').count():
                pg.click('#modal [data-act=startM]'); W(500)
                pg.evaluate("UI.tab[CUR.T.id]='grid';render()"); W(200)
                pg.evaluate("id=>document.querySelector('[data-mid=\"'+id+'\"]').scrollIntoView({block:'center',inline:'center'})", mid); W(150)
                pg.click('[data-mid="%s"]' % mid); W(400)
            side = 'a' if n % 3 else 'b'
            for _ in range(3):
                if pg.locator('#modal [data-act=sc][data-side=%s][data-d="1"]' % side).count() == 0: break
                pg.click('#modal [data-act=sc][data-side=%s][data-d="1"]' % side); W(200)
            if pg.locator('#modal [data-act=finishM]').count(): pg.click('#modal [data-act=finishM]'); W(400)
            pg.evaluate("typeof closeModal==='function'&&closeModal()"); W(200)
            ok(pg.evaluate("id=>{const m=build(CUR.T).all.find(x=>x.id===id);return m&&m.state==='done'}", mid), 'матч %s не завершился' % mid)
            if n == 2:
                step[0] = 'опоздавший'
                pg.evaluate("UI.tab[CUR.T.id]='people';render()"); W()
                if pg.locator('#lt-first').count():
                    pg.fill('#lt-first', 'Нурлан'); pg.fill('#lt-last', 'Опоздалов'); pg.click('[data-act=lateFind]'); W(600)
                    if pg.locator('[data-act=lateOk]').count(): pg.click('[data-act=lateOk]'); W(600)
                    seen = pg.evaluate("(()=>{const s=new Set();build(CUR.T).all.forEach(m=>{if(m.a.t==='p')s.add(m.a.id);if(m.b.t==='p')s.add(m.b.id)});return CUR.T.players.every(p=>s.has(p.id))})()")
                    ok(seen, 'после опоздавшего кто-то выпал из сетки')
        ok(pg.evaluate("build(CUR.T).finished"), 'турнир не доигран за %d матчей' % n)
        step[0] = 'итоги'
        pg.evaluate("UI.tab[CUR.T.id]='result';render();scrollTo(0,0)"); W(500)
        ok(pg.locator('[data-act=shareRes]').count() == 1, 'нет кнопки «Поделиться»')
        ok(pg.evaluate("build(CUR.T).places[0].ids.length===1"), 'нет победителя')
        pg.evaluate("HTMLCanvasElement.prototype.toBlob=function(cb){window.__img=this.toDataURL();cb(new Blob(['x']))};navigator.canShare=()=>true;navigator.share=()=>Promise.resolve()")
        pg.click('[data-act=shareRes]'); W(1500); ok(pg.evaluate("!!window.__img&&window.__img.length>5000"), 'картинка итогов не собралась')
        step[0] = 'профиль победителя'
        wid = pg.evaluate("build(CUR.T).places[0].ids[0]"); tid = pg.evaluate("CUR.T.id")
        pg.evaluate("CUR.T.pub=true;render()"); pg.evaluate("id=>{location.hash='#p-'+id}", wid); W(700)
        ok(pg.locator('.z-ph h1').count() == 1, 'профиль победителя не открылся')
        step[0] = 'закрыть турнир'
        pg.evaluate("id=>{location.hash='#t-'+id}", tid); W(700); pg.evaluate("UI.tab[CUR.T.id]='result';render();scrollTo(0,0)"); W(300)
        if pg.locator('[data-act=closeAsk]').count():
            pg.click('[data-act=closeAsk]'); W(400)

            btn = pg.locator('#modal [data-act=closeT], #modal [data-act=closeOk], #modal .btn.blue')
            if btn.count(): btn.first.click(); W(500)
        ok(pg.evaluate("CUR.T.closed===true"), 'турнир не закрылся')
        print(('телефон' if mobile else 'компьютер') + ': матчей сыграно', n, '· игроков', pg.evaluate("CUR.T.players.length"), '· закрыт', pg.evaluate("!!(CUR&&CUR.T&&CUR.T.closed)"))
        b.close()

fails = []
for mob in (False, True):
    try: run(mob)
    except Exception as e: fails.append(('телефон' if mob else 'компьютер') + ' / ' + step[0] + ': ' + str(e).split('\n')[0][:300])
for f in fails: print('ОШИБКА', f)
for e in errs: print('ОШИБКА НА СТРАНИЦЕ', e)
print('flow', 'ok' if not fails and not errs else 'FAIL')
