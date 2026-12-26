#!/usr/bin/env python3
"""キュッポケ 第3.86版：BGM を FM 音源に（kyuppoke-src/patch386.py・js/kyu-fm.js・js/fm-songs.js）の確かめ。
使い方: python3 tests/test_web_fm386.py
  1  エンジンが読める（KyuFM v1・曲 4つ・どれも 1周 60〜90 秒）
  2  タップの前は 音を出さない（AudioContext を作らない）。タイトルの曲は 前もって書き出すだけ（OfflineAudioContext）
  3  タップのあと：ホームで「ポケットの空」がループで鳴る（loop・ループの長さ＝バッファの長さ・128 サンプルの倍数）・ピーク ≤ -1 dBFS
  4  音量：BGM と 効果音が 別（つまみ・端末に保存・読みなおしても同じ）。おと OFF でも BGM は鳴る／BGM OFF でも効果音は鳴る
  5  画面が変わる：前の曲を 0.5 秒で小さくしてから 次の曲（次の曲の始まりは 0.5 秒より後）
  6  ループのつなぎ目：1周の書き出しと「2周つづけて書き出したもの」のまん中が 同じ（つなぎ目でプチッとしない）
  7  同時に鳴る FM の声は 6 まで（4曲とも）。上限を 3 にすると 3 まで
  8  止める・もどす（オープニング映像・裏など）：位置を覚えて 続きから
  9  効果音は 矩形波（BGM とちがう音）
  10 エラー 0
"""
import functools, http.server, os, pathlib, socketserver, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kyuppo_kit_pw as KIT
from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
fails = []
def ok(cond, msg, info=''):
    print(('  OK  ' if cond else '  NG  ') + msg + (('  … ' + str(info)[:400]) if info and not cond else ''), flush=True)
    if not cond: fails.append(msg)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(REPO.parent))); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/%s/' % (srv.server_address[1], REPO.name)
COUNT = """(()=>{ window.__acNew = 0; for (const k of ['AudioContext','webkitAudioContext']) { const A = window[k]; if (!A) continue;
  window[k] = new Proxy(A, { construct(t, a) { window.__acNew++; return Reflect.construct(t, a); } }); } })();"""
ST = "()=>{ const g=__game,B=g.BGM; return {cur:B.cur, fm:B.g?(B.g.fm||null):null, src:!!(B.g&&B.g.src), timer:!!B.timer, notes:B.notes, pos:g.bgmFmPos(), st:g.SND.ctx?g.SND.ctx.state:null}; }"

def open_page(b, ctx=None, tap=True):
    ctx = ctx or b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP', timezone_id='Asia/Tokyo')
    ctx.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=''))
    ctx.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=404, body=''))
    ctx.route(KIT.PATTERN, KIT._sync_handler)
    pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(COUNT)
    pg.goto(BASE, wait_until='load')
    pg.wait_for_function('()=>window.__game&&window.__game.G', timeout=20000)
    return ctx, pg, errs

def to_home(pg):
    pg.evaluate("()=>{ __game.setSound(true); __game.setBgm(true); }")
    pg.mouse.click(195, 300)
    pg.wait_for_function("()=>__game.G.screen==='home'", timeout=8000); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ for (const id of ['lbPop','pbPop','gdGift','shibaTut']) { const e=document.getElementById(id); if (e) e.hidden=true; } }")

def ready(pg):
    pg.wait_for_function("()=>{ const g=__game,G=g.G; return G.screen==='play' && G.phase!=='intro' && !(g.TR&&g.TR.on) && g.canAim(); }", timeout=20000); pg.wait_for_timeout(200)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx, pg, errs = open_page(b)

    print('[1] エンジン')
    r = pg.evaluate("""()=>({ v: KyuFM.version, ok: __game.FMB.ok, ids: Object.keys(KYU_FM_SONGS), maxV: KyuFM.CONFIG.maxVoices,
      len: Object.fromEntries(Object.entries(KYU_FM_SONGS).map(([k,s])=>[k, s.bars*16*60/s.bpm/4])) })""")
    ok(r['v'] == 1 and r['ok'] and sorted(r['ids']) == ['battle', 'boss', 'field', 'title'] and r['maxV'] == 6, 'KyuFM v1・曲 4つ・声 6', r)
    ok(all(60 <= x <= 90 for x in r['len'].values()), 'どの曲も 1周 60〜90 秒', r['len'])

    print('[2] タップの前')
    pg.wait_for_function("()=>!!__game.FMB.buf.title", timeout=15000)
    r = pg.evaluate("()=>({ ac: window.__acNew, ctx: !!__game.SND.ctx, title: !!__game.FMB.buf.title, started: __game.BGM.started })")
    ok(r['ac'] == 0 and not r['ctx'] and not r['started'], 'タップの前は AudioContext を作らない（音を出さない）', r)
    ok(r['title'], 'タイトルの曲は 前もって書き出しておく（音は出さない）', r)

    print('[3] タップのあと（ホーム）')
    to_home(pg)
    pg.wait_for_function("()=>__game.BGM.g && __game.BGM.g.fm==='title' && __game.BGM.g.src", timeout=10000)
    a = pg.evaluate(ST); pg.wait_for_timeout(1000); c = pg.evaluate(ST)
    ok(c['fm'] == 'title' and c['timer'] and c['notes'] > a['notes'] and c['pos'] > a['pos'], 'ホーム：ポケットの空 が鳴りつづける', c)
    r = pg.evaluate("""()=>{ const g=__game.BGM.g, s=g.src, bf=s.buffer, d=bf.getChannelData(0); let pk=0; for (let i=0;i<d.length;i++) pk=Math.max(pk,Math.abs(d[i]));
      return { loop: s.loop, ls: s.loopStart, le: s.loopEnd, dur: bf.duration, frames: bf.length, peakDb: 20*Math.log10(pk), ac: window.__acNew }; }""")
    ok(r['loop'] and r['ls'] == 0 and abs(r['le'] - r['dur']) < 1e-9 and r['frames'] % 128 == 0 and 60 <= r['dur'] <= 90, 'バッファをそのまま切れ目なくループ（128 サンプルの倍数）', r)
    ok(r['peakDb'] <= -1, 'ピーク ≤ -1 dBFS', r)

    print('[4] 音量・ON/OFF')
    r = pg.evaluate("""async ()=>{ const g=__game,S=g.SND; g.setVol('bgm',0.3); await new Promise(r=>setTimeout(r,250)); const a={bgm:S.bgmOut.gain.value, sfx:S.master.gain.value};
      S.last={}; g.sfx('hio'); g.setVol('sfx',0.5); await new Promise(r=>setTimeout(r,250));   /* 鳴っている間だけ 値が進む（Chrome） */ const b={bgm:S.bgmOut.gain.value, sfx:S.master.gain.value};
      return { a, b, store:[localStorage.getItem('ichinyan-bowl-bgmvol'), localStorage.getItem('ichinyan-bowl-sfxvol')], ui:[document.getElementById('bgmVol').value, document.getElementById('sfxVol').value] }; }""")
    ok(abs(r['a']['bgm'] - 0.3) < 0.01 and abs(r['a']['sfx'] - 0.45) < 0.01, 'BGM の音量だけ変わる', r)
    ok(abs(r['b']['sfx'] - 0.225) < 0.01 and abs(r['b']['bgm'] - 0.3) < 0.01, '効果音の音量だけ変わる', r)
    ok(r['store'] == ['30', '50'] and r['ui'] == ['30', '50'], '端末に保存・つまみも同じ', r)
    pg.evaluate("()=>__game.setSound(false)"); a = pg.evaluate(ST); pg.wait_for_timeout(700); c = pg.evaluate(ST)
    s1 = pg.evaluate("()=>{ __game.SND.last={}; return __game.sfx('wall',0.7); }")
    ok(c['src'] and c['notes'] > a['notes'] and s1 is False, 'おと OFF：効果音は鳴らない・BGM は鳴る', dict(c, sfx=s1))
    pg.evaluate("()=>{ __game.setSound(true); __game.setBgm(false); }"); a = pg.evaluate(ST); pg.wait_for_timeout(700); c = pg.evaluate(ST)
    s2 = pg.evaluate("()=>{ __game.SND.last={}; return __game.sfx('wall',0.7); }")
    ok(not c['timer'] and c['notes'] == a['notes'] and s2 is True, 'BGM OFF：BGM は止まる・効果音は鳴る', dict(c, sfx=s2))
    pg.evaluate("()=>__game.setBgm(true)"); pg.mouse.click(4, 430); pg.wait_for_timeout(400)
    pg.wait_for_function("()=>__game.BGM.g && __game.BGM.g.src", timeout=5000); ok(True, 'BGM ON：もどる')

    print('[5] 画面が変わる：前の曲を消してから')
    r = pg.evaluate("""async ()=>{ const g=__game, c=g.SND.ctx; window.__old=g.BGM.g; const t0=c.currentTime, v0=__old.bus.gain.value; g.loadCourse(0);
      await new Promise(r=>setTimeout(r,250)); const mid=__old.bus.gain.value; await new Promise(r=>setTimeout(r,900)); const end=__old.bus.gain.value, n=g.BGM.g;
      return { v0, mid, end, fade: g.BGM_FADE, newId: n&&n.fm, start: n&&n.src ? n.t0 - t0 : null }; }""")
    ok(r['v0'] > 0.1 and 0 < r['mid'] < r['v0'] and r['end'] == 0, '前の曲は 0.5 秒で小さくなって消える', r)
    ok(r['newId'] == 'waku' and r['start'] is not None and r['start'] >= r['fade'], '次の曲（ころりん勝負）は 前の曲が消えてから始まる', r)
    ready(pg)

    print('[8] 止める・もどす（オープニング映像の間・裏に回ったとき と同じ bgmPause → bgmPlay）')
    pg.wait_for_timeout(600)
    r = pg.evaluate("""async ()=>{ const g=__game, B=g.BGM; const p0=g.bgmFmPos(); g.bgmPause(); const kept=B.fmPos? B.fmPos.off : (B.g&&B.g.off); const src=!!(B.g&&B.g.src);
      await new Promise(r=>setTimeout(r,500)); g.bgmPlay(); await new Promise(r=>setTimeout(r,800)); return { p0, kept, srcAfterHide: src, p1: g.bgmFmPos(), playing: !!(B.g&&B.g.src) }; }""")
    ok(r['srcAfterHide'] is False and r['kept'] is not None and abs(r['kept'] - r['p0']) < 0.3, '止めると 位置を覚える', r)
    ok(r['playing'] and r['p1'] is not None and r['kept'] <= r['p1'] < r['kept'] + 1.2, 'もどると 続きから（止めていた間は進まない）', r)

    print('[9] 効果音は矩形波')
    r = pg.evaluate("""()=>{ const P=OscillatorNode.prototype, d=Object.getOwnPropertyDescriptor(P,'type'), seen=[]; Object.defineProperty(P,'type',{configurable:true,get(){return d.get.call(this);},set(v){seen.push(v); d.set.call(this,v);}});
      const S=__game.SND; for (const n of ['kill','pop','click','cupin','hio','miss','bossHit','wall','land','fly','bite','zoom','tick']) { S.last={}; __game.sfx(n, 1); }
      Object.defineProperty(P,'type',d); return seen; }""")
    ok(len(r) > 10 and set(r) == {'square'}, '効果音の音色は ぜんぶ square', sorted(set(r)))

    print('[6・7] ループのつなぎ目・声の数')
    r = pg.evaluate("""async ()=>{ const out={};
      for (const id of Object.keys(KYU_FM_SONGS)) { const S=KYU_FM_SONGS[id], q=KyuFM.sequence(S), al=KyuFM.allocate(q.events, q.len); out[id]={ max: KyuFM.maxOverlap(al.notes,-1e9,1e9) }; }
      const keep=KyuFM.CONFIG.maxVoices; KyuFM.CONFIG.maxVoices=3; const q=KyuFM.sequence(KYU_FM_SONGS.battle); out.cap3=KyuFM.maxOverlap(KyuFM.allocate(q.events,q.len).notes,-1e9,1e9); KyuFM.CONFIG.maxVoices=keep;
      const S=KYU_FM_SONGS.boss, B=S.bars, dbl=v=>Array.isArray(v)&&v.length===B?v.concat(v):v, S2=Object.assign({},S,{bars:2*B});
      ['chords','mel','bass','pad','arp','drums'].forEach(k=>S2[k]=dbl(S[k])); S2.crashAt=S.crashAt.concat(S.crashAt.map(x=>x+B));
      const a=await KyuFM.render(S,{fixedNoise:true}), n=a.buffer.length, c=await KyuFM.render(S2,{fixedNoise:true,loopFrames:2*n}), d=a.buffer.getChannelData(0), e=c.buffer.getChannelData(0);
      let m=0; for (let j=-3000;j<3000;j++) m=Math.max(m,Math.abs(d[(j+n)%n]-e[n+j])); out.seam={maxDiff:m, voices:a.stats.maxVoices, last:d[n-1], first:d[0], contLast:e[n-1], contFirst:e[n]}; return out; }""")
    ok(all(r[k]['max'] <= 6 for k in ['title', 'field', 'battle', 'boss']), 'FM の声は どの曲も 同時に 6 まで', r)
    ok(r['cap3'] <= 3, '上限を 3 にすると 3 まで（うばう しくみ）', r['cap3'])
    ok(r['seam']['maxDiff'] < 1e-3 and r['seam']['voices'] <= 6, 'ループのつなぎ目 = 2周つづけて鳴らしたときと同じ（切れ目なし）', r['seam'])

    ok(not errs, 'エラー 0', errs); ctx.close()

    print('[4b] 読みなおしても音量は同じ')
    c2 = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True, locale='ja-JP')
    c2.add_init_script("localStorage.setItem('ichinyan-bowl-bgmvol','40'); localStorage.setItem('ichinyan-bowl-sfxvol','70');")
    ctx, pg, errs = open_page(b, c2)
    to_home(pg)
    r = pg.evaluate("()=>({ v: __game.VOL, ui: [document.getElementById('bgmVol').value, document.getElementById('sfxVol').value], bgm: __game.SND.bgmOut.gain.value, sfx: __game.SND.master.gain.value })")
    ok(abs(r['v']['bgm'] - 0.4) < 1e-6 and abs(r['v']['sfx'] - 0.7) < 1e-6 and r['ui'] == ['40', '70'] and abs(r['bgm'] - 0.4) < 0.01 and abs(r['sfx'] - 0.315) < 0.01, '保存した音量で始まる', r)
    ok(not errs, 'エラー 0', errs); ctx.close()
    b.close()

print('\n' + ('すべて OK' if not fails else 'NG %d 件: ' % len(fails) + ' / '.join(fails)))
sys.exit(1 if fails else 0)
