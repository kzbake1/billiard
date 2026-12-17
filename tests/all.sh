#!/bin/sh
# Все проверки перед выпуском. Итог в конце: «ВСЁ ОК» или список упавших.
cd "$(dirname "$0")/.." || exit 1
sh tests/mkcopy.sh >/dev/null
(curl -s -o /dev/null http://localhost:8765/index.html) || (cd ../site_t && setsid python3 -m http.server 8765 >/dev/null 2>&1 &) ; sleep 1
FAIL=""
chk(){ name="$1"; shift; out=$("$@" 2>&1); echo "$out" | grep -Eq "$EXPECT" || { FAIL="$FAIL $name"; echo "--- $name ---"; echo "$out" | tail -6; }; }
EXPECT="fails 0" chk t2 sh -c "node tests/t2.js | grep -c 'fails 0' | grep -q 2 && echo 'fails 0'"
EXPECT="fails 0" chk merge_done node tests/merge_done.js
EXPECT="clash fails 0" chk clash node tests/clash.js
EXPECT="resync ok" chk resync python3 tests/resync.py
EXPECT="soon_past ok" chk soon_past python3 tests/soon_past.py
EXPECT="login_private ok" chk login_private python3 tests/login_private.py
EXPECT="replace_p ok 393" chk replace_p python3 tests/replace_p.py
EXPECT="qsrc ok" chk qsrc python3 tests/qsrc.py
EXPECT="tbl_fresh ok" chk tbl_fresh python3 tests/tbl_fresh.py
EXPECT="org ok" chk org python3 tests/org.py
EXPECT="sync_fin ok" chk sync_fin python3 tests/sync_fin.py
EXPECT="name_lock ok" chk name_lock python3 tests/name_lock.py
EXPECT="audit2 ok" chk audit2 python3 tests/audit2.py
EXPECT="home_ux ok" chk home_ux python3 tests/home_ux.py
EXPECT="deep fails 0" chk late node tests/late.js
EXPECT="deep fails 0" chk late_old env BV=2 node tests/late.js
EXPECT="deep fails 0" chk late_v3 env BV=3 node tests/late.js
EXPECT="fails 0" chk r1first node tests/r1first.js
EXPECT="^\[\]$" chk console python3 tests/console_errors.py
EXPECT="hits 0 jslinks 0" chk xss python3 tests/xss.py
EXPECT="guest ok" chk guest python3 tests/guest.py
EXPECT="pult ok" chk pult python3 tests/pult_open.py
EXPECT="pphoto ok" chk pphoto python3 tests/pphoto.py
EXPECT="mfa ok" chk mfa python3 tests/mfa.py
EXPECT="csp ok" chk csp python3 tests/csp.py
EXPECT="cal ok" chk cal python3 tests/cal.py
EXPECT="ads ok" chk ads python3 tests/ads.py
EXPECT="flow ok" chk flow python3 tests/flow.py
EXPECT="visual ok" chk visual python3 tests/visual.py
[ -z "$FAIL" ] && echo "ВСЁ ОК" || echo "УПАЛИ:$FAIL"
