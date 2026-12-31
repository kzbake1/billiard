#!/bin/sh
# Все проверки перед выпуском — параллельно (по 4 сразу). Итог в конце: «ВСЁ ОК» или список упавших.
# 17.12.2026: раньше шли по очереди (~8 мин), теперь ~3 мин
cd "$(dirname "$0")/.." || exit 1
sh tests/mkcopy.sh >/dev/null
(curl -s -o /dev/null http://localhost:8765/index.html) || (cd ../site_t && setsid python3 -m http.server 8765 >/dev/null 2>&1 &) ; sleep 1
R=$(mktemp -d)
cat > "$R/list" <<'LIST'
t2	fails 0	sh -c "node tests/t2.js | grep -c 'fails 0' | grep -q 2 && echo 'fails 0'"
merge_done	fails 0	node tests/merge_done.js
clash	clash fails 0	node tests/clash.js
resync	resync ok	python3 tests/resync.py
soon_past	soon_past ok	python3 tests/soon_past.py
login_private	login_private ok	python3 tests/login_private.py
replace_p	replace_p ok 393	python3 tests/replace_p.py
qsrc	qsrc ok	python3 tests/qsrc.py
tbl_fresh	tbl_fresh ok	python3 tests/tbl_fresh.py
org	org ok	python3 tests/org.py
points	points ok	python3 tests/points.py
hours	hours ok	python3 tests/hours.py
sync_fin	sync_fin ok	python3 tests/sync_fin.py
name_lock	name_lock ok	python3 tests/name_lock.py
audit2	audit2 ok	python3 tests/audit2.py
home_ux	home_ux ok	python3 tests/home_ux.py
done_days	done_days ok	python3 tests/done_days.py
safari_img	safari_img ok	python3 tests/safari_img.py
sticky_rounds	sticky_rounds ok	python3 tests/sticky_rounds.py
pub_phone	pub_phone ok	python3 tests/pub_phone.py
many_t	many_t ok	python3 tests/many_t.py
fin	fin fails 0	node tests/fin.js
hide_stats	hide_stats ok	python3 tests/hide_stats.py
zui	zui ok	python3 tests/zui.py
capname	capname ok	python3 tests/capname.py
pl_diff	pl_diff ok	python3 tests/pl_diff.py
unbuild	unbuild ok	python3 tests/unbuild.py
lessons	lessons ok	python3 tests/lessons.py
ask_rmp	ask_rmp ok	python3 tests/ask_rmp.py
undraw	undraw ok	python3 tests/undraw.py
seat_reset	seat_reset ok	python3 tests/seat_reset.py
err_visible	err_visible ok	python3 tests/err_visible.py
zoom_fix	zoom_fix ok	python3 tests/zoom_fix.py
bracket_tall_phone	bracket_tall_phone ok	python3 tests/bracket_tall_phone.py
finish_race	finish_race ok	python3 tests/finish_race.py
manifest	manifest ok	python3 tests/manifest.py
busy_else	busy_else ok	python3 tests/busy_else.py
intl_flags	intl_flags ok	python3 tests/intl_flags.py
cab_now	cab_now ok	python3 tests/cab_now.py
obs_hist	obs_hist ok	python3 tests/obs_hist.py
obs_logic	obs_logic ok	python3 tests/obs_logic.py
obs_anim	obs_anim ok	python3 tests/obs_anim.py
obs_grid	obs_grid ok	python3 tests/obs_grid.py
qlinks	qlinks ok	python3 tests/qlinks.py
save_hang	save_hang ok	python3 tests/save_hang.py
wide	wide ok 348	node tests/wide.js
wide_ui	wide_ui ok	python3 tests/wide_ui.py
late	deep fails 0	node tests/late.js
late_draw	fails 0	node tests/late_draw.js
race	race ok	python3 tests/race.py
fix	fails 0	node tests/fix.js
fix_ui	fix_ui ok	python3 tests/fix_ui.py
newclub	newclub ok	python3 tests/newclub.py
halt	halt ok	python3 tests/halt.py
late_old	deep fails 0	env BV=2 node tests/late.js
late_v3	deep fails 0	env BV=3 node tests/late.js
r1first	fails 0	node tests/r1first.js
console	^\[\]$	python3 tests/console_errors.py
xss	hits 0 jslinks 0	python3 tests/xss.py
guest	guest ok	python3 tests/guest.py
pult	pult ok	python3 tests/pult_open.py
pphoto	pphoto ok	python3 tests/pphoto.py
mfa	mfa ok	python3 tests/mfa.py
csp	csp ok	python3 tests/csp.py
cal	cal ok	python3 tests/cal.py
ads	ads ok	python3 tests/ads.py
flow	flow ok	python3 tests/flow.py
visual	visual ok	python3 tests/visual.py
LIST
# визуальные снимки — последними и отдельно (чувствительны к нагрузке)
grep -v '^visual' "$R/list" | tr '\n' '\0' | xargs -0 -P 4 -I{} sh tests/_run1.sh {} "$R"
rm -rf tests/visual/out; mkdir -p tests/visual/out
printf 'visual_d\tvisual ok\tpython3 tests/visual.py --view=d\0visual_m\tvisual ok\tpython3 tests/visual.py --view=m\0' | xargs -0 -P 2 -I{} sh tests/_run1.sh {} "$R"
FAIL=""; for f in "$R"/*.fail; do [ -e "$f" ] || continue; cat "$f"; FAIL="$FAIL $(basename "$f" .fail)"; done
rm -rf "$R"
[ -z "$FAIL" ] && echo "ВСЁ ОК" || echo "УПАЛИ:$FAIL"
