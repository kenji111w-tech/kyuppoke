#!/usr/bin/env python3
"""キュッポケ Web 版（GitHub Pages）の index.html を作る。
もと：team/src の build.sh でできる1ファイル（第3.71版 = /home/claude/team/ichinyan-bowl.v371.html, md5 e80e5f2e…。第3.70版は /home/claude/ichinyan-bowl.html, md5 bdfd4f66…）。
いまは第3.88版 = /home/claude/kyuppoke-src/ichinyan-bowl.v388.html（第3.87版に kyuppoke-src/patch388.py でオーナー決定 A-2〔ルートを使った初クリアは5・ルートで決めたHIOはごほうびなし（あとで自分の力で）・全部表示のアイテムは3・6・9面だけ〕と B-1〔安いルート＝最初の一手〕を足したもの。patch388.py は tools/route387 にも写してある）。
  第3.87版 = /home/claude/kyuppoke-src/ichinyan-bowl.v387.html（第3.86版に kyuppoke-src/patch387.py で ルートの買う画面・広告の案内・ヒントのさそい・上の札・2面の説明・クリア画面の並び を足したもの。コイン・値段・物理・面は同じ。patch387.py は tools/route387 にも写してある）。
  第3.86版 = /home/claude/kyuppoke-src/ichinyan-bowl.v386.html（第3.85版に kyuppoke-src/patch386.py で BGM を FM 音源〔共通エンジン js/kyu-fm.js＝brand/fm/kyu-fm.js・曲 js/fm-songs.js。m4a はやめた〕・音量のつまみ・効果音を矩形波に を足したもの。遊び・面・記録は同じ。patch386.py は tools/fm386 にも写してある）。
  第3.85版 = ichinyan-bowl.v385.html（第3.84版に kyuppoke-src/patch385.py で 見た目と音の磨き〔キュッポの共通リグの表情・新しい曲 3つ＝audio/*.m4a・敵のツヤ・タイトルの帯・HUD〕を足したもの。遊び・面・記録は同じ。patch385.py は tools/polish385 にも写してある）。
  第3.84版 = ichinyan-bowl.v384.html（第3.83版に kyuppoke-src/patch384.py・stages384.json で 「敵まで一直線」だった面の作りなおし その4 を足したもの。オーナーの許しで 面の形を少し変えた面がある。patch384.py は tools/stages384 にも写してある）。
  第3.83版 = ichinyan-bowl.v383.html（第3.82版に kyuppoke-src/patch383.py・stages383.json で 「敵まで一直線」だった面の作りなおし その3〔23面〕を足したもの。patch383.py は tools/stages383 にも写してある）。
  第3.82版 = ichinyan-bowl.v382.html（第3.81版に kyuppoke-src/patch382.py・stages382.json で 「敵まで一直線」だった面の作りなおし その2〔18面〕を足したもの。patch382.py は tools/stages382 にも写してある）。
  第3.81版 = ichinyan-bowl.v381.html（第3.80版に kyuppoke-src/patch381.py・stages381.json で 最初の照準の直し・「敵まで一直線」だった面の作りなおし その1 を足したもの）。
  第3.80版 = ichinyan-bowl.v380.html（第3.79版に kyuppoke-src/patch380.py・stages380.json で 81〜100面の作りなおし（と残りの直し）を足したもの）。
  第3.79版 = ichinyan-bowl.v379.html（第3.78版に kyuppoke-src/patch379.py・stages379.json で 61〜80面の作りなおしを足したもの）。
  第3.78版 = ichinyan-bowl.v378.html（第3.77版に kyuppoke-src/patch378.py・stages378.json で 41〜60面の作りなおし・22・26面の直し・33・39面のルートと★3 の課題の入れかえを足したもの）。
  第3.77版 = ichinyan-bowl.v377.html（第3.76版に kyuppoke-src/patch377.py・stages377.json で 21〜40面の残りの作りなおし・23・38面の直し・7・19・20面の直しを足したもの）。
  第3.76版 = ichinyan-bowl.v376.html（第3.75版に kyuppoke-src/patch376.py・stages376.json で 21〜40面のうち9面の作りなおしを足したもの）。
  第3.75版 = ichinyan-bowl.v375.html（第3.74版に kyuppoke-src/patch375.py・stages375.json で 1〜20面の作りなおしを足したもの）。
  第3.74版 = /home/claude/kyuppoke-src/ichinyan-bowl.v375.html（第3.73版に kyuppoke-src/patch374.py で 看板ゲーム化レビュー 7 れんぞくチャレンジ・8 空の進み を足したもの）。
  第3.73版 = ichinyan-bowl.v373.html（第3.72版に patch373.py で 看板ゲーム化レビュー 1〜6 の見た目と音を足したもの）。
  第3.72版 = ichinyan-bowl.v372.html（team が無くなったので、第3.71版の index.html から tools/unwrap_web.py で
  もとを取りだし、ころりんポケット（ルート）を使った記録の印を足したもの）。もとが無いときは python3 tools/unwrap_web.py で index.html から取りだせる
ゲームの中身・遊び・見た目は変えない。足すのは次だけ（どれも「1回だけ出てくる文字」を目印に差しこむ。目印が無い・2つ以上ならやめる）：
  1. 文書の形（<!doctype html><html><head>…</head><body>…</body></html>）。アプリの build-www.mjs と同じ包み方（</style> のあとで head を閉じる）
  2. head：文字コード・キュッポ工房のゲームid・manifest・アイコン（icons/）・ホーム画面用（全画面）の meta。もとの data: の apple-touch-icon は icons/icon-180.png に
  3. ホームの下に帯の空き場所 #other-games-slot（tools/web/web.css）
  4. 引き継ぎコード（KQ2）をブラウザでも：transfer.js の APP.store を、Web では window.__kyuWebXfer（localStorage）に（tools/web/web-glue.js）。
     設定（きせかえ）の「引き継ぎ」に短い説明。カレンダーの予定はこれまでどおり出さない・入れない・消さない（XF_LOCAL）
  5. キュッポ工房キット（https://kenji111w-tech.github.io/kit/kyuppo-brand.js）を </body> の前で読む
使い方: python3 tools/build_web.py [もとの HTML] [出力先]   （省略時 /home/claude/kyuppoke-src/ichinyan-bowl.v388.html → ./index.html）
  --artifact：claude.ai のページ（アーティファクト）用。4（引き継ぎ）だけを入れた1ファイル（文書の形・キット・manifest・帯なし）。
             前のページで「引き継ぎコードを出す」を使えるようにして、記録を Web 版へ移すためのもの（公開するかはディレクターが決める）
"""
import hashlib, json, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
ARTIFACT = '--artifact' in sys.argv
SRC = pathlib.Path(ARGS[0] if len(ARGS) > 0 else '/home/claude/kyuppoke-src/ichinyan-bowl.v388.html')   # 第3.74版（看板ゲーム化 7・8）。第3.73版（看板ゲーム化 1〜6）。第3.72版（ルートを使った記録の印）は ichinyan-bowl.v372.html。第3.71版は /home/claude/team/ichinyan-bowl.v371.html
OUT = pathlib.Path(ARGS[1] if len(ARGS) > 1 else REPO / 'index.html')
if ARTIFACT and len(ARGS) < 2:
    print('build_web: --artifact は出力先を指定する', file=sys.stderr); sys.exit(1)
KIT = '<script src="https://kenji111w-tech.github.io/kit/kyuppo-brand.js" defer></script>'


def die(m):
    print('build_web: ' + m, file=sys.stderr)
    sys.exit(1)


def once(s, old, new, what):
    n = s.count(old)
    if n != 1:
        die('%s：目印が %d 個（1個のはず）: %s' % (what, n, old[:80]))
    return s.replace(old, new)


raw = SRC.read_bytes()
md5 = hashlib.md5(raw).hexdigest()
s = raw.decode('utf-8')
if s.lstrip().lower().startswith('<!doctype') or '<html' in s[:2000].lower():
    die('もとの HTML にすでに文書の形がある（包み方を見直す）')

WEB_NOTE = 'アプリなど ほかの場所で出した引き継ぎコードを「入れる」にはりつけると、記録が移ります。このページの記録も「出す」でコードにできます（カレンダーの予定は移りません）'
WEB_EN = {
    WEB_NOTE: 'Paste a transfer code made somewhere else (such as the app) into “Enter” to move your records here. You can also turn this page\'s records into a code with “Get”. (Calendar events are not transferred.)',
    'コードを出したあと、この端末で遊んだ分は引き継がれません': 'Anything you play on this device after getting the code won\'t be transferred.',
}

# ---- 2. head ----
head_add = (HERE / 'web' / 'web-head.html').read_text(encoding='utf-8')
adapter = head_add[head_add.index('<script>'):head_add.index('</script>') + len('</script>\n')]
apple = s[s.index('<link rel="apple-touch-icon"'):]
apple = apple[:apple.index('>') + 1]
if not ARTIFACT:
    s = once(s, apple + '\n', '', 'もとの apple-touch-icon')
# ---- 3. 帯の空き場所（ホームのカレンダーのカードのすぐ下・タブの上） ----
if not ARTIFACT:
  s = once(s, '<button id="homeCal" class="hm-cal" type="button" aria-label="カレンダーを開く"></button>',
         '<button id="homeCal" class="hm-cal" type="button" aria-label="カレンダーを開く"></button>\n    <div id="other-games-slot"></div>', '帯の空き場所')
  css = (HERE / 'web' / 'web.css').read_text(encoding='utf-8')
  s = once(s, '</style>\n', css + '</style>\n', 'CSS')

# ---- 4. 引き継ぎ（transfer.js） ----
OK0 = 'function xfOk() { return !!(APP && APP.store && typeof APP.store.keys === "function" && !APP.fallback && window.crypto && crypto.subtle); }'
s = once(s, OK0,
         '// Web 版（GitHub Pages）：アプリの保存（APP.store）の代わりに、端末の localStorage（tools/web/web-head.html の window.__kyuWebXfer）で引き継ぎコードを出す・入れる\n'
         'function xfWeb() { if (APP) return null; try { const w = window.__kyuWebXfer; return w && typeof w.keys === "function" ? w : null; } catch (e) { return null; } }\n'
         'function xfOk() { if (!APP) return !!(xfWeb() && window.crypto && crypto.subtle); return !!(APP && APP.store && typeof APP.store.keys === "function" && !APP.fallback && window.crypto && crypto.subtle); }',
         'xfOk')
s = once(s, 'try { ks = APP.store.keys(); } catch (e) {}', 'try { ks = (APP ? APP.store : xfWeb()).keys(); } catch (e) {}', 'xfKeys')
s = once(s, 'const st = APP.store, used = xfUsed();', 'const st = APP ? APP.store : xfWeb(), used = xfUsed();', 'xfApply の保存先')
s = once(s, 'st.setItem = () => {}; st.removeItem = () => {};', 'st.setItem = () => {}; st.removeItem = () => {}; if (!APP) Store.setItem = () => {};', 'xfApply の書きこみ止め')
s = once(s, 'if (!APP || !$("skSecData") || $("skSecXfer")) return;', 'if ((!APP && !xfWeb()) || !$("skSecData") || $("skSecXfer")) return;', 'xfSetUI')
H3 = 'sec.append(xfEl("h3", { textContent: "引き継ぎ" }), mk("xferOutBtn", "引き継ぎコードを出す", "out"), mk("xferInBtn", "引き継ぎコードを入れる", "in"));'
s = once(s, H3, H3 + '\n  if (!APP) sec.append(xfEl("p", { id: "xferWebNote", className: "xf-note", textContent: ' + json.dumps(WEB_NOTE, ensure_ascii=False) + ' }));', '引き継ぎの説明')
WARN = '"コードを出したあと、この端末で遊んだ分は引き継がれません。「広告を消す」は新しい端末で「購入を復元」してね"'
W0 = '$("xferWarn").textContent = out ? '
s = once(s, W0 + WARN, W0 + '(APP ? ' + WARN + ' : "コードを出したあと、この端末で遊んだ分は引き継がれません")', '出すときの注意')
s = once(s, '\nwindow.__game = {', '\nObject.assign(EN, ' + json.dumps(WEB_EN, ensure_ascii=False) + ');   // Web 版の文の英語\nwindow.__game = {', '英語')

if ARTIFACT:
    out = '<!-- 第3.70版＋引き継ぎコード（ブラウザ）：tools/build_web.py --artifact（もと md5 %s） -->\n' % md5 + adapter + s
    OUT.write_text(out, encoding='utf-8')
    print('built %s (%d bytes, artifact) from %s md5 %s' % (OUT, len(out.encode('utf-8')), SRC, md5))
    sys.exit(0)

# ---- 1. 文書の形 ＋ 5. キット ----
se = '</style>\n'
hb = s.index(se) + len(se)
glue = (HERE / 'web' / 'web-glue.js').read_text(encoding='utf-8')
stamp = '<!-- キュッポケ Web 版：もと %s（md5 %s）を tools/build_web.py で包んだもの -->\n' % (SRC.name, md5)
out = ('<!doctype html>\n<html>\n<head>\n' + head_add + stamp + s[:hb] + '</head>\n<body>\n' + s[hb:]
       + '<script>\n' + glue + '</script>\n' + KIT + '\n</body>\n</html>\n')
tmp = OUT.with_suffix('.tmp')
tmp.write_text(out, encoding='utf-8')
os.replace(tmp, OUT)
print('built %s (%d bytes) from %s md5 %s' % (OUT, len(out.encode('utf-8')), SRC, md5))
