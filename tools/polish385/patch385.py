"""第3.85版：見た目と音の磨き（KYUPPO WORKS キャラクター設定書 /home/claude/brand/kyuppo-bible.md の見本）。
遊び・面・物理・判定・点・記録は変えない（さわるのは 絵・CSS・BGM の鳴らし方だけ）。
  1. キュッポの共通リグ（/home/claude/brand/bible/kyuppo-rig.js）を 1つ目の <script> として入れる。
     ゲームの顔（drawKyuppo）に 新しい表情を足す：わくわく・こまった・びっくり・しゅうちゅう・えっへん（今までの ふつう・にっこり・しょんぼり・あくび はそのまま）
     いつ出すか（表示だけ）：引っぱっている間＝しゅうちゅう／敵をたおす・ボスに当てる＝わくわく／ボスげきは＝えっへん／壁・かみつき＝びっくり＋びくっ（ポーズ flinch）
                            ／はずれ・おしい＝こまった／最後の1球で構えている＝こまった。動きを減らす設定では びくっ はしない
  2. BGM：新しいオリジナル曲 3つ（audio/kyuppoke-field.m4a・kyuppoke-battle.m4a・kyuppoke-boss.m4a。作曲は /home/claude/ui-refresh/audio-src/kyuppoke_tracks.py）。
     「のんびり」「ワクワク」「ボス」の場所で、読めたら 新しい曲に（0.35 秒で入れかえ）。読めない（アプリ・アーティファクト・file:// など）ときは今までの合成の曲のまま。
     鳴らし方は今までの時計（bgmTick）のまま：曲を 0.5 秒くらいのきれはしに分けて 予約する → ポーズ・裏に回る・アラームのあとの作りなおし・音量下げ（ダッキング）は 今までどおり
     曲えらびの「ころころポケット」は今までの曲のまま
  3. 敵・ボス：キュッポと同じ「ツヤ」（左上の白い光）をつけて そろえる（コロ・トゲ・ラック・チョクン〔箱は左上の細い光〕・ボス。フワは白いのでなし。形・色・大きさ・当たりは同じ）
  4. タイトル：オープニング映像の上下の黒い帯を 空と芝生の色に。下に小さく KYUPPO WORKS の円形マーク
  5. 遊ぶ画面の上の帯（HUD）：うしろにうすい影の帯・数字を太く読みやすく（大きさ・並びは同じ）
使い方: python3 patch385.py   （ichinyan-bowl.v384.html → ichinyan-bowl.v385.html）"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v384.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v385.html'
RIG = pathlib.Path('/home/claude/brand/bible/kyuppo-rig.js')
s = SRC.read_text(encoding='utf-8')


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 1. 共通リグ ＋ 顔 =================
rig = RIG.read_text(encoding='utf-8')
assert '</script' not in rig
once('<script>', '<script>/* 第3.85版：キュッポの共通リグ（KYUPPO WORKS brand/bible/kyuppo-rig.js） */\n' + rig + '</script>\n<script>', 'script')

once('  const fc = opts.face, ink = "#3a2630";\n',
     '  const fc = opts.face, ink = "#3a2630";\n'
     '  if (RIG_FACES[fc] && window.KyuppoRig) {   // 第3.85版：共通リグの表情（顔の座標は ゲームの顔と同じ＝目が x±20・y128）\n'
     '    c.fillStyle = "rgba(255,179,193,.85)"; for (const k of [-1, 1]) { c.beginPath(); c.ellipse(110 + k * 38, 144, 11, 6.5, 0, 0, Math.PI * 2); c.fill(); }\n'
     '    KyuppoRig.face(c, fc, { x: 110, y: 128, s: 1, skipExtra: s < 0.3 }); KYU.rig = (KYU.rig || 0) + 1;\n'
     '  } else {\n', 'face0')
once('  else { c.beginPath(); c.moveTo(102, 145); c.quadraticCurveTo(106, 151, 110, 145); c.quadraticCurveTo(114, 151, 118, 145); c.stroke(); }\n',
     '  else { c.beginPath(); c.moveTo(102, 145); c.quadraticCurveTo(106, 151, 110, 145); c.quadraticCurveTo(114, 151, 118, 145); c.stroke(); }\n  }\n', 'face1')

once('  if (G.sadT > 0) return { face: "sad", k: 1 };\n',
     '  if (G.sadT > 0) return { face: "sad", k: 1 };\n'
     '  { const ev = G.faceEv, now = performance.now() / 1000; if (ev && now < ev.until) return { face: ev.face, k: 1, pose: ev.pose, t: now - ev.at }; }   // 第3.85版：できごとの表情（表示だけ）\n'
     '  if (G.drag && G.drag.armed && G.phase === "aim") return { face: "focused", k: 1 };   // 第3.85版：引っぱっている間\n'
     '  if (G.phase === "aim" && G.stock === 1 && G.courseIndex >= 0 && !(G.idleT >= IDLE_YAWN)) return { face: "worried", k: 1 };   // 第3.85版：最後の1球\n', 'faceNow')
once('const SAD_TIME = 0.8 + 1.6,',
     '// 第3.85版：共通リグの表情・できごと → 表情（表示だけ。点・判定は見ない）\n'
     'const RIG_FACES = { excited: 1, worried: 1, surprised: 1, focused: 1, proud: 1, wink: 1, blink: 1 };\n'
     'const FACE_EV = { kill: ["excited", 0.9], bossHit: ["excited", 0.7], bossKo: ["proud", 1.6], wall: ["surprised", 0.5, "flinch"], bite: ["surprised", 0.7, "flinch"], miss: ["worried", 1.4], oshii: ["worried", 1.2] };\n'
     'function faceEvent(name) { const f = FACE_EV[name]; if (!f || G.screen !== "play") return; const now = performance.now() / 1000; G.faceEv = { face: f[0], until: now + f[1], pose: f[2] || null, at: now }; }\n'
     'const SAD_TIME = 0.8 + 1.6,', 'faceEv')
once('  if (SANDBOX) return false;   // 第3.19版', '  if (SANDBOX) return false;   // 第3.19版\n  try { faceEvent(name); } catch (e) {}   // 第3.85版：キュッポの表情（音が OFF でも）\n  //', 'sfx')
once('else { const f = faceNow(); drawKyuppo(ctx, r, 0, { feet: true, face: f.face, yawnK: f.k }); }',
     'else { const f = faceNow(); if (f.pose && window.KyuppoRig && !motionLow()) { const q = KyuppoRig.pose(f.pose, f.t || 0); ctx.translate((q.dx || 0) * r, q.dy * r + r); ctx.rotate(q.rot); ctx.scale(q.sx, q.sy); ctx.translate(0, -r); }   // 第3.85版：びくっ（表示だけ）\n'
     '      drawKyuppo(ctx, r, 0, { feet: true, face: f.face, yawnK: f.k }); }', 'ball')

# ホーム：まばたき（3.8 秒ごとに 0.14 秒）と ときどきウインク（表示だけ）
once('  c.save(); c.translate(W / 2, H * 0.5 + Math.sin(t * 3) * 3); drawKyuppo(c, 64, 0, { feet: true }); c.restore();\n}',
     '  c.save(); c.translate(W / 2, H * 0.5 + Math.sin(t * 3) * 3); drawKyuppo(c, 64, 0, { feet: true, face: (t % 11) > 7 && (t % 11) < 7.9 ? "wink" : (t % 3.8) < 0.14 ? "blink" : undefined }); c.restore();   // 第3.85版：まばたき・ウインク\n}', 'home')
# クリア：パネルの右上に 小さなキュッポ（ホールインワン＝わくわく・パーより少ない＝えっへん・ほか＝にっこり）。表示だけ
once('<div class="clr-body" id="clrBody">', '<canvas id="clrKyu" width="128" height="128" aria-hidden="true"></canvas><div class="clr-body" id="clrBody">', 'clrKyu')
once('function courseClear() {', r"""function clrKyuDraw() {   // 第3.85版：クリアのキュッポ（表示だけ）
  const cv = $("clrKyu"); if (!cv) return; const c = cv.getContext("2d"), st = G.strokes || 0, par = (G.stage && G.stage.par) || 3;
  const o = st === 1 ? { face: "excited" } : st > 0 && st < par ? { face: "proud" } : { face: "smile", happy: true };
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 128, 128); c.translate(64, 70); try { drawKyuppo(c, 44, -0.06, Object.assign({ feet: true }, o)); } catch (e) {}
  cv.dataset.face = o.face; cv.classList.remove("kr-pop"); void cv.offsetWidth; cv.classList.add("kr-pop");
}
new MutationObserver(() => { if (!$("clearScreen").hidden) clrKyuDraw(); }).observe($("clearScreen"), { attributes: true, attributeFilter: ["hidden"] });
function courseClear() {""", 'clrfn')

# ================= 2. BGM（ファイルの曲・読めないときは今までの合成） =================
once('const BGM_SONGS = ["auto", "koro", "nonbiri", "waku"],',
     r'''// ---------- 第3.85版：新しいオリジナル曲（m4a）。のんびり＝「ころころ 草原のたび」・ワクワク＝「ポケットの ぼうけん」・ボス＝「巨大な 影の門」 ----------
// 読めたらその曲を、0.5 秒くらいのきれはしに分けて 今までの時計（bgmTick）で予約する（ポーズ・裏・アラーム・ダッキングは今までどおり）。読めないときは今までの合成の曲
const BGM_FILES = { nonbiri: { url: "audio/kyuppoke-field.m4a", len: 64.0, name: "草原のたび" }, waku: { url: "audio/kyuppoke-battle.m4a", len: 58.181818, name: "ぼうけん" }, boss: { url: "audio/kyuppoke-boss.m4a", len: 57.142857, name: "影の門" } };
const BGMF = { buf: {}, loading: {}, failed: {}, trim: 0.82, slices: 0 };
function bgmM4A(ab) {   // m4a の elst（曲の長さ・先頭の余白）。kyu-music.js と同じ
  try { const v = new DataView(ab), ty = p => String.fromCharCode(v.getUint8(p + 4), v.getUint8(p + 5), v.getUint8(p + 6), v.getUint8(p + 7));
    const ch = (a, b, nm) => { for (let p = a; p + 8 <= b;) { let z = v.getUint32(p); if (z === 0) z = b - p; if (z < 8) return -1; if (ty(p) === nm) return p; p += z; } return -1; }, en = p => p + v.getUint32(p);
    const mo = ch(0, ab.byteLength, "moov"); if (mo < 0) return null; const mv = ch(mo + 8, en(mo), "mvhd"), tr = ch(mo + 8, en(mo), "trak"); if (mv < 0 || tr < 0) return null;
    const ed = ch(tr + 8, en(tr), "edts"), md = ch(tr + 8, en(tr), "mdia"); if (ed < 0 || md < 0) return null; const el = ch(ed + 8, en(ed), "elst"), mh = ch(md + 8, en(md), "mdhd"); if (el < 0 || mh < 0) return null;
    const ts = p => v.getUint8(p + 8) === 1 ? v.getUint32(p + 28) : v.getUint32(p + 20), M = ts(mv), D = ts(mh), ver = v.getUint8(el + 8);
    const seg = ver === 1 ? v.getUint32(el + 16) * 4294967296 + v.getUint32(el + 20) : v.getUint32(el + 16), mt = ver === 1 ? v.getInt32(el + 28) : v.getInt32(el + 20);
    return M && D && seg > 0 && mt >= 0 ? { len: seg / M, priming: mt / D } : null; } catch (e) { return null; }
}
function bgmRegion(b, meta, E) {   // 先頭の余白が残るブラウザ・残らないブラウザの両方に合わせる
  const sr = b.sampleRate, D = b.length / sr; E = meta && meta.len ? meta.len : E; let st = 0;
  for (const p of meta && meta.priming != null ? [meta.priming] : [2112 / 44100, 1024 / 44100]) { if (p <= 0 || D - E < p - 0.0005) continue;
    const d = b.getChannelData(0), n = Math.floor(p * sr) - 16; let pk = 0; for (let i = 0; i < n; i++) pk = Math.max(pk, Math.abs(d[i])); if (pk < 0.05) { st = p; break; } }
  const len = Math.min(D - st, E), n = Math.max(1, Math.round(len / 0.5));
  return { start: st, len, n, st: len / n };
}
function bgmFileLoad(id) {
  const F = BGM_FILES[id], c = SND.ctx; if (!F || !c || BGMF.buf[id] || BGMF.loading[id] || BGMF.failed[id] || !/^https?:$/.test(location.protocol) || typeof fetch !== "function") return;
  BGMF.loading[id] = true;
  fetch(F.url).then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); }).then(ab => { const meta = bgmM4A(ab);
    return new Promise((res, rej) => { const p = c.decodeAudioData(ab, res, rej); if (p && p.then) p.then(res, rej); }).then(b => ({ b, meta })); })
    .then(({ b, meta }) => { BGMF.loading[id] = false; BGMF.buf[id] = { b, r: bgmRegion(b, meta, F.len) }; if (BGM.cur === id && BGM.g && !BGM.g.file) bgmScene(BGM.panel); })
    .catch(() => { BGMF.loading[id] = false; BGMF.failed[id] = true; });
}
function bgmFileGraph(id) { return (c, d) => { const bus = c.createGain(), trim = c.createGain(); bus.gain.value = BGM_VOL; trim.gain.value = BGMF.trim; trim.connect(bus); bus.connect(d); return { bus, lead: trim, trim, file: id }; }; }
function bgmFileStep(c, g, step, t) {   // きれはし1つ。つなぎ目は 前後 6ms ずつ重ねて 直線で入れかえる（同じ音どうしなので 和は もとの音のまま・プチッとしない）。曲の頭と終わりは重ねない（曲の中で つながっている）
  const B = BGMF.buf[g.file]; if (!B) return 0; const X = 0.006, R = B.r, st = R.st, off = R.start + step * st, first = step === 0, last = step === R.n - 1;
  const pre = first ? 0 : Math.max(0, Math.min(X, t)), t0 = t - pre, t1 = last ? t + st : t + st + X;   // 時計の 0 秒（作りなおした直後）より前には置かない
  const s = c.createBufferSource(), ga = c.createGain(); s.buffer = B.b; s.connect(ga); ga.connect(g.trim);
  if (first) ga.gain.setValueAtTime(1, t0); else { ga.gain.setValueAtTime(0, t0); ga.gain.linearRampToValueAtTime(1, t + X); }
  if (!last) { ga.gain.setValueAtTime(1, t + st - X); ga.gain.linearRampToValueAtTime(0, t1); }
  s.start(t0, Math.max(0, off - pre), t1 - t0); BGMF.slices++; return 1;
}
function bgmT(id) { const B = BGMF.buf[id]; return B ? { name: BGM_FILES[id].name, st: B.r.st, n: B.r.n, step: bgmFileStep, graph: bgmFileGraph(id), file: id } : (BGM_TRACKS[id] || BGM_TRACKS.koro); }
const BGM_SONGS = ["auto", "koro", "nonbiri", "waku"],''', 'bgmfiles')
once('  const T = BGM_TRACKS[BGM.cur] || BGM_TRACKS.koro;   // 第3.25版：今の曲',
     '  const T = BGM.g.file ? bgmT(BGM.g.file) : (BGM_TRACKS[BGM.cur] || BGM_TRACKS.koro);   // 第3.25版：今の曲。第3.85版：ファイルの曲', 'tick')
once('  if (!BGM.g) { BGM.cur = bgmWant(); BGM.g = BGM_TRACKS[BGM.cur].graph(SND.ctx, SND.ctx.destination); }',
     '  if (!BGM.g) { BGM.cur = bgmWant(); BGM.g = bgmT(BGM.cur).graph(SND.ctx, SND.ctx.destination); BGM.step = BGM.g.file ? BGM.step % bgmT(BGM.cur).n : BGM.step; }\n  bgmFileLoad(BGM.cur); bgmFileLoad("nonbiri"); bgmFileLoad("waku");   // 第3.85版', 'play')
once('const w = bgmWant(); if (w === BGM.cur) return;',
     'const w = bgmWant(); bgmFileLoad(w); if (w === BGM.cur && (!BGM.g || (BGM.g.file || null) === (BGMF.buf[w] ? w : null))) return;   // 第3.85版：読めたらファイルの曲に入れかえ', 'scene0')
once('  BGM.g = SND.ctx ? BGM_TRACKS[w].graph(SND.ctx, SND.ctx.destination) : null;',
     '  BGM.g = SND.ctx ? bgmT(w).graph(SND.ctx, SND.ctx.destination) : null;', 'scene1')

once('Object.assign(window.__game, { app: () => APP, Store, SH_APP_SOON });', 'Object.assign(window.__game, { app: () => APP, Store, SH_APP_SOON });\nObject.assign(window.__game, { drawKyuppo, faceEvent, RIG_FACES, FACE_EV, clrKyuDraw, BGMF, BGM_FILES, bgmT, bgmFileStep, bgmFileLoad, bgmRegion });   // 第3.85版', 'expose')

# ================= 3. 敵・ボスのツヤ =================
SHINE = ' foeShine(c, r);   // 第3.85版：キュッポと同じツヤ'
once('c.strokeStyle = "#5a0d08"; c.lineWidth = Math.max(1, r * 0.07); c.stroke();', 'c.strokeStyle = "#5a0d08"; c.lineWidth = Math.max(1, r * 0.07); c.stroke();' + SHINE + '\n   ', 'koro')
once('c.strokeStyle = "#2e0c5c"; c.lineWidth = Math.max(1, r * 0.07); c.stroke();', 'c.strokeStyle = "#2e0c5c"; c.lineWidth = Math.max(1, r * 0.07); c.stroke();' + SHINE + '\n   ', 'toge')
once('  c.strokeStyle = L.ink; c.lineWidth = Math.max(1.5, r * 0.06); c.stroke();\n', '  c.strokeStyle = L.ink; c.lineWidth = Math.max(1.5, r * 0.06); c.stroke(); foeShine(c, r);   // 第3.85版：ツヤ\n', 'boss')
once('c.strokeStyle = "#3c3830"; c.lineWidth = Math.max(1, r * 0.07); c.stroke();', 'c.strokeStyle = "#3c3830"; c.lineWidth = Math.max(1, r * 0.07); c.stroke();' + SHINE + '\n   ', 'rack')
once('c.strokeStyle = "#0e2550"; c.lineWidth = Math.max(1, r * 0.06); c.strokeRect(-r * 0.7, -r * 0.6, r * 1.4, r * 1.2);', 'c.strokeStyle = "#0e2550"; c.lineWidth = Math.max(1, r * 0.06); c.strokeRect(-r * 0.7, -r * 0.6, r * 1.4, r * 1.2);\n    if (r >= 5) { c.fillStyle = "rgba(255,255,255,.45)"; c.fillRect(-r * 0.6, -r * 0.5, r * 0.34, r * 0.1); }   // 第3.85版：箱のツヤ（左上）', 'chokun')
once('function drawEnemy(c, e, r) {',
     'function foeShine(c, r) { if (r < 5) return; c.save(); c.translate(-r * 0.42, -r * 0.5); c.rotate(-0.6); c.fillStyle = "rgba(255,255,255,.5)"; c.beginPath(); c.ellipse(0, 0, r * 0.24, r * 0.13, 0, 0, Math.PI * 2); c.fill(); c.restore(); }   // 第3.85版：設定書の「ツヤ」（左上・白 50%）\n'
     'function drawEnemy(c, e, r) {', 'shinefn')

# ================= 4・5. タイトル・HUD（CSS と 1行の HTML） =================
LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19" fill="#F5C21B"/><circle cx="20" cy="20" r="15.5" fill="#17151d"/><circle cx="20" cy="20" r="10" fill="#F5C21B"/>'
        '<path d="M13 17 L12 10 L17.5 13.5Z M27 17 L28 10 L22.5 13.5Z" fill="#F5C21B" stroke="#5A3E2B" stroke-width="1"/><circle cx="20" cy="20.5" r="7" fill="#F5C21B" stroke="#5A3E2B" stroke-width="1"/>'
        '<ellipse cx="20" cy="22" rx="5.4" ry="4.4" fill="#FFFBF2"/><circle cx="18" cy="21.6" r="1" fill="#3A2630"/><circle cx="22" cy="21.6" r="1" fill="#3A2630"/></svg>')
once('<div class="t-btns">', '<div class="t-brand" aria-hidden="true">' + LOGO + '<span>KYUPPO WORKS</span></div><div class="t-btns">', 'tbrand')
CSS = '''
/* 第3.85版：見た目の磨き（KYUPPO WORKS 設定書）。大きさ・並びは変えない */
#titleScreen.op{background:linear-gradient(180deg,#8fd0f4 0,#c9e9fa 10%,#e9f6fd 30%,#8fcf7a 70%,#4f9e55 90%,#3d8a45 100%)}
#titleScreen .op-video{background:transparent}
.t-brand{position:absolute;left:0;right:0;bottom:max(10px,env(safe-area-inset-bottom,0px));display:flex;align-items:center;justify-content:center;gap:6px;pointer-events:none;z-index:1;font:900 11px/1 system-ui,sans-serif;letter-spacing:.14em;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.45);opacity:.92}
.t-brand svg{width:22px;height:22px;filter:drop-shadow(0 1px 1px rgba(0,0,0,.35))}
#clearScreen .panel{position:relative}
#clrKyu{position:absolute;top:8px;right:10px;width:56px;height:56px;pointer-events:none;z-index:1}
#clrKyu.kr-pop{animation:krPop .7s cubic-bezier(.3,1.6,.5,1) both}
@keyframes krPop{0%{transform:translateY(8px) scale(.6);opacity:0}45%{transform:translateY(-6px) scale(1.06);opacity:1}100%{transform:none;opacity:1}}
@media (max-width:360px){#clrKyu{width:42px;height:42px;top:6px;right:6px}}
@media (max-height:560px){#clrKyu{display:none}}
@media (prefers-reduced-motion:reduce){#clrKyu.kr-pop{animation:none}}
#titleScreen:not(.op) .t-brand{color:var(--ink);text-shadow:none;opacity:.7}
.hud{background:linear-gradient(180deg,rgba(8,6,24,.5),rgba(8,6,24,.18) 70%,rgba(8,6,24,0));border-radius:0 0 16px 16px}
.course-name{text-shadow:0 1px 0 rgba(0,0,0,.35)}
.stats b,.stock b{font-weight:900;font-variant-numeric:tabular-nums;color:var(--ink);text-shadow:0 1px 0 rgba(0,0,0,.3)}
'''
i = s.index('</style>')
s = s[:i] + CSS + s[i:]

OUT.write_text(s, encoding='utf-8')
print('ok', OUT, len(s))
