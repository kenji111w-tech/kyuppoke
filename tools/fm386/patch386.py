"""第3.86版：BGM を FM 音源（ファミコン後期の拡張音源 VRC7 っぽい 2オペレータ FM）に。オーナーの見本（キュッポケ 4曲）。
遊び・面・物理・判定・点・記録・見た目は変えない（さわるのは 音だけ ＋ 設定の「おと」に音量のつまみ 2つ）。
  1. KYUPPO WORKS 共通の FM エンジン（/home/claude/kyuppoke/js/kyu-fm.js ＝ /home/claude/brand/fm/kyu-fm.js の写し）と
     キュッポケの曲（/home/claude/kyuppoke/js/fm-songs.js）を 1つ目の <script> の前に入れる
  2. BGM：m4a（audio/*.m4a）をやめて FM の 4曲に。タイトル・ホーム＝ポケットの空／メニュー＝草原のたび／ふつうの面＝ころりん勝負／ボス面＝影の門
     曲は OfflineAudioContext で 1回だけ書き出し（ほしい曲だけ・あとで・空いた時間に）→ AudioBufferSourceNode で 切れ目なくループ
     今までの時計（bgmTick）は 何拍目かを数えるだけ。止める（裏・オープニング映像・BGM OFF・アラームのあとの作りなおし）ときは 位置を覚えて、もどると続きから
     画面が変わると 前の曲を 0.5 秒で消してから 次の曲。書き出せないブラウザは 今までの合成の曲
  3. 音の出口：リミッター（音割れ止め）を 1つ。BGM と 効果音を 別の音量に（設定の「おと」に つまみ 2つ・端末に保存）。ON/OFF は今までどおり
  4. 効果音：BGM とはっきり ちがうように 矩形波に（sine・triangle・sawtooth を square に。大きさは 同じくらいに下げる）。ノイズの音は そのまま
使い方: python3 patch386.py   （ichinyan-bowl.v385.html → ichinyan-bowl.v386.html）"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'ichinyan-bowl.v385.html'
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'ichinyan-bowl.v386.html'
FM = pathlib.Path('/home/claude/kyuppoke/js/kyu-fm.js')
SONGS = pathlib.Path('/home/claude/kyuppoke/js/fm-songs.js')
s = SRC.read_text(encoding='utf-8')


def once(old, new, what):
    global s
    n = s.count(old)
    if n != 1:
        sys.exit('%s: %d' % (what, n))
    s = s.replace(old, new)


# ================= 1. エンジンと曲 =================
fm, songs = FM.read_text(encoding='utf-8'), SONGS.read_text(encoding='utf-8')
assert '</script' not in fm and '</script' not in songs
once('<script>/* 第3.85版：キュッポの共通リグ', '<script>/* 第3.86版：FM 音源（KYUPPO WORKS kyu-fm.js）とキュッポケの曲（fm-songs.js） */\n' + fm + '\n' + songs + '</script>\n<script>/* 第3.85版：キュッポの共通リグ', 'fm')

# ================= 3. 音の出口・音量 =================
once('try { BGM.on = Store.getItem("ichinyan-bowl-bgm") !== "0"; } catch (e) {}\n',
     'try { BGM.on = Store.getItem("ichinyan-bowl-bgm") !== "0"; } catch (e) {}\n'
     '// 第3.86版：BGM と効果音の音量（0〜1・端末に保存。ON/OFF は今までどおり soundBtn・bgmBtn）\n'
     'const VOL = { bgm: 1, sfx: 1 }, SFX_BASE = 0.45;\n'
     'try { for (const k of ["bgm", "sfx"]) { const v = Store.getItem("ichinyan-bowl-" + k + "vol"); if (v != null && v !== "" && isFinite(+v)) VOL[k] = Math.max(0, Math.min(1, +v / 100)); } } catch (e) {}\n'
     'function bgmDest() { return SND.bgmOut || SND.ctx.destination; }\n', 'vol')
once('SND.ctx = new AC(); SND.master = SND.ctx.createGain(); SND.master.gain.value = 0.45; SND.master.connect(SND.ctx.destination); sndWatch(); }',
     'SND.ctx = new AC(); sndOutputs(); sndWatch(); }', 'unlockctx')
once('function sndSleep() {',
     'function sndOutputs() {   // 第3.86版：効果音（SND.master）と BGM（SND.bgmOut）を別の音量で → リミッター（音割れ止め）→ スピーカー\n'
     '  const c = SND.ctx, lim = window.KyuFM ? KyuFM.limiter(c) : null; SND.out = lim ? lim.input : c.destination; if (lim) lim.output.connect(c.destination);\n'
     '  SND.master = c.createGain(); SND.master.gain.value = SFX_BASE * VOL.sfx; SND.master.connect(SND.out);\n'
     '  SND.bgmOut = c.createGain(); SND.bgmOut.gain.value = VOL.bgm; SND.bgmOut.connect(SND.out);\n'
     '}\n'
     'function setVol(kind, v) {   // 第3.86版：音量（0〜1）\n'
     '  if (kind !== "bgm" && kind !== "sfx") return null; VOL[kind] = Math.max(0, Math.min(1, +v || 0)); try { Store.setItem("ichinyan-bowl-" + kind + "vol", String(Math.round(VOL[kind] * 100))); } catch (e) {}\n'
     '  const node = kind === "bgm" ? SND.bgmOut : SND.master, to = kind === "bgm" ? VOL.bgm : SFX_BASE * VOL.sfx;\n'
     '  if (node && SND.ctx) { try { const t = SND.ctx.currentTime; node.gain.cancelScheduledValues(t); node.gain.setValueAtTime(node.gain.value, t); node.gain.linearRampToValueAtTime(to, t + 0.08); } catch (e) { node.gain.value = to; } }\n'
     '  const el = $(kind + "Vol"); if (el && +el.value !== Math.round(VOL[kind] * 100)) el.value = Math.round(VOL[kind] * 100); return VOL[kind];\n'
     '}\n'
     'function sndSleep() {', 'outputs')
once('<button id="bgmSongBtn" class="sub" type="button">曲 おまかせ</button></section>',
     '<button id="bgmSongBtn" class="sub" type="button">曲 おまかせ</button>'
     '<label class="vol-row" for="bgmVol"><span>BGM の大きさ</span><input id="bgmVol" type="range" min="0" max="100" step="10" value="100"></label>'
     '<label class="vol-row" for="sfxVol"><span>おとの大きさ</span><input id="sfxVol" type="range" min="0" max="100" step="10" value="100"></label></section>', 'volui')
once('#skinPicker .sk-sec>h3{',
     '#skinPicker .vol-row{display:flex;align-items:center;gap:10px;min-height:40px;padding:0 4px;font-size:calc(14px*var(--fs));font-weight:700;color:var(--ink)}\n'
     '#skinPicker .vol-row>span{flex:0 0 auto;white-space:nowrap}#skinPicker .vol-row>input{flex:1 1 auto;min-width:0;accent-color:#f5c21b}\n'
     '#skinPicker .sk-sec>h3{', 'volcss')
once('$("bgmBtn").addEventListener("click", () => setBgm(!BGM.on));\n',
     '$("bgmBtn").addEventListener("click", () => setBgm(!BGM.on));\n'
     'for (const k of ["bgm", "sfx"]) { const el = $(k + "Vol"); el.value = Math.round(VOL[k] * 100); el.addEventListener("input", () => setVol(k, el.value / 100)); el.addEventListener("change", () => { if (k === "sfx") { SND.last = {}; sfx("click"); } }); }   // 第3.86版\n', 'volbind')

# ================= 4. 効果音を矩形波に =================
once('  o.type = type; o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);\n  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.012);',
     '  o.type = "square"; vol *= SFX_SQ[type] || 1;   // 第3.86版：効果音は矩形波（FM の BGM と はっきり ちがう音に。大きさは 同じくらいに）\n'
     '  o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + dur);\n  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.012);', 'tone')
once('function tone(type, f0, f1, t0, dur, vol) {', 'const SFX_SQ = { sine: 0.42, triangle: 0.5, sawtooth: 0.7, square: 1 };   // 第3.86版：矩形波にしたときの 大きさ合わせ\nfunction tone(type, f0, f1, t0, dur, vol) {', 'sq')
once('o.type = "sawtooth"; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f0 * (1.25 + 0.2 * p), t + dur);',
     'o.type = "square"; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f0 * (1.25 + 0.2 * p), t + dur);   // 第3.86版：矩形波', 'bite')
once('hum.type = "triangle";', 'hum.type = "square";   /* 第3.86版 */', 'whir')
once('hg.gain.value = 0.35;', 'hg.gain.value = 0.2;', 'whirvol')

# ================= 2. BGM を FM に =================
a = s.index('// ---------- 第3.85版：新しいオリジナル曲（m4a）')
b = s.index('const BGM_SONGS = ["auto", "koro", "nonbiri", "waku"],')
s = s[:a] + r'''// ---------- 第3.86版：BGM を FM 音源に（KYUPPO WORKS kyu-fm.js・曲は fm-songs.js。m4a はやめた） ----------
// title＝ポケットの空（タイトル・ホーム）・nonbiri＝草原のたび（メニュー）・waku＝ころりん勝負（ふつうの面）・boss＝影の門（ボス面）
// 曲は OfflineAudioContext で 1回だけ書き出し（ほしい曲だけ・あとで・空いた時間に）→ 切れ目なくループ（AudioBufferSourceNode.loop）。
// 今までの時計（bgmTick）は 何拍目かを数えるだけ（BGM.notes）。止める（bgmPause）ときは 位置を覚えて止め、もどると続きから。書き出せないブラウザは 今までの合成の曲
// FMB.level：今までの m4a と 同じくらいの大きさに（FM の曲は ピーク -5 dB にそろえて書き出すので 少し上げる）
const FM_IDS = { title: "title", nonbiri: "field", waku: "battle", boss: "boss" }, BGM_FADE = 0.5;
const FMB = { buf: {}, wait: {}, failed: {}, level: 1.15, starts: 0, halts: 0, ok: !!(window.KyuFM && KyuFM.supported && window.KYU_FM_SONGS) };
Object.assign(EN, { "ポケットの空": "Pocket Sky", "草原のたび": "Meadow Journey", "ころりん勝負": "Roll-Off Showdown", "影の門": "Gate of Shadows", "BGM の大きさ": "Music volume", "おとの大きさ": "Sound volume",
  "曲 ポケットの空": "Song: Pocket Sky", "曲 草原のたび": "Song: Meadow Journey", "曲 ころりん勝負": "Song: Roll-Off Showdown", "曲 影の門": "Song: Gate of Shadows" });
function bgmFmLoad(id) {
  if (!FMB.ok || !FM_IDS[id] || FMB.buf[id] || FMB.wait[id] || FMB.failed[id]) return;
  FMB.wait[id] = true;
  KyuFM.renderCached(KYU_FM_SONGS, FM_IDS[id]).then(r => { FMB.wait[id] = false; FMB.buf[id] = r; bgmFmNext(); },
    () => { FMB.wait[id] = false; FMB.failed[id] = true; if (BGM.g && BGM.g.fm === id) { const was = !!BGM.timer; bgmStop(); if (was) bgmPlay(); } });   // だめなら今までの合成の曲
}
function bgmFmNext() {   // 次に要りそうな曲を 1つずつ、空いた時間に書き出す（BGM を始める前は タイトルの曲だけ）
  if (!FMB.ok || Object.keys(FMB.wait).some(k => FMB.wait[k])) return;
  const id = (BGM.started && BGM.on ? [BGM.cur, "title", "nonbiri", "waku", "boss"] : ["title"]).find(k => FM_IDS[k] && !FMB.buf[k] && !FMB.failed[k]); if (!id) return;
  const go = () => bgmFmLoad(id); if (window.requestIdleCallback) requestIdleCallback(go, { timeout: 2500 }); else setTimeout(go, 400);
}
function bgmFmGraph(id) { return (c, d) => {
  const bus = c.createGain(), trim = c.createGain(), fade = c.createGain(); bus.gain.value = BGM_VOL; trim.gain.value = FMB.level; fade.gain.value = 0; fade.connect(trim); trim.connect(bus); bus.connect(d);
  const keep = BGM.fmPos && BGM.fmPos.id === id ? BGM.fmPos.off : 0; BGM.fmPos = null;
  return { bus, lead: trim, trim, fade, fm: id, src: null, t0: 0, off: keep };
}; }
function bgmFmStep(c, g, step, t) {   // 16分音符1つぶん：曲がまだ書き出せていなければ待つ・できていれば（はじめの1回だけ）ループを始める
  const B = FMB.buf[g.fm]; if (!B) { bgmFmLoad(g.fm); return 0; }
  if (!g.src) { g.src = KyuFM.loopSource(c, B.buffer, g.fade, t, g.off); g.t0 = t; g.fade.gain.cancelScheduledValues(t); g.fade.gain.setValueAtTime(0, t); g.fade.gain.linearRampToValueAtTime(1, t + 0.04); FMB.starts++; }
  return 1;
}
function bgmFmHalt(g) {   // 止める：位置を覚えて 30ms で消す（もどると bgmFmStep が続きから）
  if (!g || !g.src || !SND.ctx) return; const c = SND.ctx, t = c.currentTime, L = g.src.buffer.duration;
  g.off = ((g.off + Math.max(0, t - g.t0)) % L + L) % L; BGM.fmPos = { id: g.fm, off: g.off }; FMB.halts++;
  try { g.fade.gain.cancelScheduledValues(t); g.fade.gain.setValueAtTime(g.fade.gain.value, t); g.fade.gain.linearRampToValueAtTime(0, t + 0.03); g.src.stop(t + 0.04); } catch (e) {}
  g.src = null;
}
function bgmFmPos() { const g = BGM.g; if (!g || !g.src || !SND.ctx) return null; const L = g.src.buffer.duration; return ((g.off + Math.max(0, SND.ctx.currentTime - g.t0)) % L + L) % L; }   // 確かめ用：いまの位置（秒）
function bgmT(id) {
  const S = FMB.ok && FM_IDS[id] && !FMB.failed[id] ? KYU_FM_SONGS[FM_IDS[id]] : null;
  return S ? { name: S.name, st: 60 / S.bpm / 4, n: S.bars * 16, step: bgmFmStep, graph: bgmFmGraph(id), fm: id } : (BGM_TRACKS[id] || BGM_TRACKS.nonbiri);
}
bgmFmNext();   // 読みこみのあと 空いた時間に タイトルの曲だけ 先に書き出しておく（音は出さない。音はタップのあと）
''' + s[b:]
once('const BGM_SONGS = ["auto", "koro", "nonbiri", "waku"],', 'const BGM_SONGS = ["auto", "title", "nonbiri", "waku", "boss"],', 'songs')
once('const BGM_CALM = ["titleScreen", "homeScreen",', 'const BGM_TITLE = ["titleScreen", "homeScreen"];   // 第3.86版：タイトル・ホームは「ポケットの空」\nconst BGM_CALM = ["titleScreen", "homeScreen",', 'title')
once('BGM.song = "auto"; BGM.panel = "titleScreen"; BGM.cur = "nonbiri";', 'BGM.song = "auto"; BGM.panel = "titleScreen"; BGM.cur = "title";', 'cur')
once('function bgmWant() { return BGM.song !== "auto" ? BGM.song : BGM_CALM.includes(BGM.panel) ? "nonbiri"',
     'function bgmWant() { return BGM.song !== "auto" ? BGM.song : BGM_TITLE.includes(BGM.panel) ? "title" : BGM_CALM.includes(BGM.panel) ? "nonbiri"', 'want')
a = s.index('function bgmScene(id) {')
b = s.index('function setBgmSong(v) {')
s = s[:a] + r'''function bgmScene(id) {   // showOnly から呼ぶ：画面が変わったら曲を合わせる（同じ曲なら続きから）。第3.86版：前の曲を BGM_FADE 秒で消してから 次の曲
  BGM.panel = id; const w = bgmWant(); bgmFmLoad(w); if (w === BGM.cur) return;
  BGM.fmPos = null;
  if (!BGM.g) { BGM.cur = w; BGM.step = 0; return; }
  const was = !!BGM.timer, old = BGM.g; if (BGM.timer) { clearInterval(BGM.timer); BGM.timer = 0; } BGM.g = null;
  try { const t = SND.ctx.currentTime, gg = old.bus.gain; gg.cancelScheduledValues(t); gg.setValueAtTime(gg.value, t); gg.linearRampToValueAtTime(0, t + BGM_FADE);
    setTimeout(() => { try { if (old.src) old.src.stop(); old.bus.disconnect(); } catch (e) {} }, BGM_FADE * 1000 + 250); } catch (e) {}
  BGM.cur = w; BGM.step = 0; BGM.nextT = SND.ctx ? SND.ctx.currentTime + BGM_FADE + 0.05 : 0;
  BGM.g = SND.ctx ? bgmT(w).graph(SND.ctx, bgmDest()) : null;
  if (was) { BGM.timer = setInterval(bgmTick, 50); bgmTick(); }
}
''' + s[b:]
once('  $("bgmSongBtn").textContent = "曲 " + (BGM.song === "auto" ? "おまかせ" : BGM_TRACKS[BGM.song].name); bgmScene(BGM.panel); return BGM.song;',
     '  $("bgmSongBtn").textContent = "曲 " + (BGM.song === "auto" ? "おまかせ" : bgmT(BGM.song).name); bgmScene(BGM.panel); return BGM.song;', 'songbtn0')
once('$("bgmSongBtn").textContent = "曲 " + (BGM.song === "auto" ? "おまかせ" : BGM_TRACKS[BGM.song].name);',
     '$("bgmSongBtn").textContent = "曲 " + (BGM.song === "auto" ? "おまかせ" : bgmT(BGM.song).name);', 'songbtn1')
once('  const T = BGM.g.file ? bgmT(BGM.g.file) : (BGM_TRACKS[BGM.cur] || BGM_TRACKS.koro);   // 第3.25版：今の曲。第3.85版：ファイルの曲',
     '  const T = BGM.g.fm ? bgmT(BGM.g.fm) : (BGM_TRACKS[BGM.cur] || BGM_TRACKS.nonbiri);   // 第3.25版：今の曲。第3.86版：FM の曲', 'tick')
once('  if (!BGM.g) { BGM.cur = bgmWant(); BGM.g = bgmT(BGM.cur).graph(SND.ctx, SND.ctx.destination); BGM.step = BGM.g.file ? BGM.step % bgmT(BGM.cur).n : BGM.step; }\n  bgmFileLoad(BGM.cur); bgmFileLoad("nonbiri"); bgmFileLoad("waku");   // 第3.85版',
     '  if (!BGM.g) { BGM.cur = bgmWant(); BGM.g = bgmT(BGM.cur).graph(SND.ctx, bgmDest()); }\n  bgmFmLoad(BGM.cur); bgmFmNext();   // 第3.86版：FM の曲（まだなら書き出す・次の曲も あとで）', 'play')
once('function bgmPause() { if (BGM.timer) { clearInterval(BGM.timer); BGM.timer = 0; } }',
     'function bgmPause() { if (BGM.timer) { clearInterval(BGM.timer); BGM.timer = 0; } bgmFmHalt(BGM.g); }   // 第3.86版：FM の曲は位置を覚えて止める', 'pause')

once('Object.assign(window.__game, { drawKyuppo, faceEvent, RIG_FACES, FACE_EV, clrKyuDraw, BGMF, BGM_FILES, bgmT, bgmFileStep, bgmFileLoad, bgmRegion });   // 第3.85版',
     'Object.assign(window.__game, { drawKyuppo, faceEvent, RIG_FACES, FACE_EV, clrKyuDraw, bgmT });   // 第3.85版\n'
     'Object.assign(window.__game, { FMB, FM_IDS, bgmFmLoad, bgmFmHalt, bgmFmPos, bgmScene, bgmPause, bgmPlay, setVol, VOL, BGM_FADE });   // 第3.86版', 'expose')
for bad in ('.m4a', 'BGMF', 'bgmFileLoad'):
    if bad in s:
        i = s.index(bad); sys.exit('残り %s: %s' % (bad, s[i - 80:i + 80]))
OUT.write_text(s, encoding='utf-8')
print('wrote', OUT, len(s.encode('utf-8')))
