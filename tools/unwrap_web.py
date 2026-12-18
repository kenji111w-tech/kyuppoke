#!/usr/bin/env python3
"""キュッポケ Web 版の index.html から、もとの1ファイル（team/src の build.sh でできるもの）を取りだす（tools/build_web.py の逆）。
team のフォルダが無くなったときのためのもの。取りだしたものを build_web.py で包むと、index.html と同じになる（はじめの「もと md5」の行だけちがう）。
ただし、もとの apple-touch-icon（data: の画像）は index.html に残っていないので、icons/icon-180.png を data: にして、もとと同じ所（64x64 の icon の次の行）に入れる。
そのため取りだしたもの自体の md5 は、もとの md5 とはちがう（遊び・見た目は同じ。アプリのビルドに使うときは注意）。
使い方: python3 tools/unwrap_web.py [index.html] [出力先]   （省略時 ./index.html → /home/claude/kyuppoke-src/ichinyan-bowl.unwrapped.html）
"""
import base64, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
W = HERE / 'web'
SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else REPO / 'index.html')
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else '/home/claude/kyuppoke-src/ichinyan-bowl.unwrapped.html')
KIT = '<script src="https://kenji111w-tech.github.io/kit/kyuppo-brand.js" defer></script>'


def die(m):
    print('unwrap_web: ' + m, file=sys.stderr); sys.exit(1)


s = SRC.read_text(encoding='utf-8')
head_add = (W / 'web-head.html').read_text(encoding='utf-8')
glue = (W / 'web-glue.js').read_text(encoding='utf-8')
css = (W / 'web.css').read_text(encoding='utf-8')
pre = '<!doctype html>\n<html>\n<head>\n' + head_add
if not s.startswith(pre): die('頭が build_web.py の形ではない')
s = s[len(pre):]
s = s[s.index('-->\n') + 4:]   # 「もと md5」の行
# おしり：web-glue.js（版によって中身がちがう。第3.73版で変えたので、1行目の目印から後ろを切る）＋キット
tail = '</script>\n' + KIT + '\n</body>\n</html>\n'
if not s.endswith(tail): die('おしりが build_web.py の形ではない')
k = s.rfind('<script>\n' + glue.split('\n', 1)[0] + '\n')
if k < 0: die('おしりの web-glue.js が見つからない')
s = s[:k]
s = s.replace('</style>\n</head>\n<body>\n', '</style>\n', 1)


def un(new, old):
    global s
    if s.count(new) != 1: die('目印が %d 個: %s' % (s.count(new), new[:80]))
    s = s.replace(new, old)


src = (HERE / 'build_web.py').read_text(encoding='utf-8')
ns = {}
exec(src[src.index('WEB_NOTE ='):src.index('# ---- 2. head')], ns)
WEB_NOTE, WEB_EN = ns['WEB_NOTE'], ns['WEB_EN']
un('\nObject.assign(EN, ' + json.dumps(WEB_EN, ensure_ascii=False) + ');   // Web 版の文の英語\nwindow.__game = {', '\nwindow.__game = {')
WARN = '"コードを出したあと、この端末で遊んだ分は引き継がれません。「広告を消す」は新しい端末で「購入を復元」してね"'
W0 = '$("xferWarn").textContent = out ? '
un(W0 + '(APP ? ' + WARN + ' : "コードを出したあと、この端末で遊んだ分は引き継がれません")', W0 + WARN)
H3 = 'sec.append(xfEl("h3", { textContent: "引き継ぎ" }), mk("xferOutBtn", "引き継ぎコードを出す", "out"), mk("xferInBtn", "引き継ぎコードを入れる", "in"));'
un(H3 + '\n  if (!APP) sec.append(xfEl("p", { id: "xferWebNote", className: "xf-note", textContent: ' + json.dumps(WEB_NOTE, ensure_ascii=False) + ' }));', H3)
un('if ((!APP && !xfWeb()) || !$("skSecData") || $("skSecXfer")) return;', 'if (!APP || !$("skSecData") || $("skSecXfer")) return;')
un('st.setItem = () => {}; st.removeItem = () => {}; if (!APP) Store.setItem = () => {};', 'st.setItem = () => {}; st.removeItem = () => {};')
un('const st = APP ? APP.store : xfWeb(), used = xfUsed();', 'const st = APP.store, used = xfUsed();')
un('try { ks = (APP ? APP.store : xfWeb()).keys(); } catch (e) {}', 'try { ks = APP.store.keys(); } catch (e) {}')
un('// Web 版（GitHub Pages）：アプリの保存（APP.store）の代わりに、端末の localStorage（tools/web/web-head.html の window.__kyuWebXfer）で引き継ぎコードを出す・入れる\n'
   'function xfWeb() { if (APP) return null; try { const w = window.__kyuWebXfer; return w && typeof w.keys === "function" ? w : null; } catch (e) { return null; } }\n'
   'function xfOk() { if (!APP) return !!(xfWeb() && window.crypto && crypto.subtle); return !!(APP && APP.store && typeof APP.store.keys === "function" && !APP.fallback && window.crypto && crypto.subtle); }',
   'function xfOk() { return !!(APP && APP.store && typeof APP.store.keys === "function" && !APP.fallback && window.crypto && crypto.subtle); }')
un(css + '</style>\n', '</style>\n')
un('<button id="homeCal" class="hm-cal" type="button" aria-label="カレンダーを開く"></button>\n    <div id="other-games-slot"></div>', '<button id="homeCal" class="hm-cal" type="button" aria-label="カレンダーを開く"></button>')
b64 = base64.b64encode((REPO / 'icons' / 'icon-180.png').read_bytes()).decode()
i = s.index('\n', s.index('<link rel="icon"')) + 1
s = s[:i] + '<link rel="apple-touch-icon" sizes="180x180" href="data:image/png;base64,' + b64 + '">\n' + s[i:]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding='utf-8')
print('unwrapped %s → %s (%d bytes)' % (SRC, OUT, len(s.encode('utf-8'))))
