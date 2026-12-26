#!/usr/bin/env python3
"""FM の曲を ゲームと同じエンジン（js/kyu-fm.js・js/fm-songs.js）で 書き出して、聞ける m4a と数字の確かめを作る。
ヘッドレス Chromium の OfflineAudioContext → WAV → ffmpeg（AAC）。
使い方: python3 tools/fm386/render_preview.py [出力フォルダ] [秒数（0=2周）] [曲…]
確かめ：ピーク ≤ -1 dBFS・ループのつなぎ目（最後→最初の差が ふつうのとなりどうしの差の範囲）・同時に鳴る FM の声 ≤ 6"""
import base64, json, math, pathlib, struct, subprocess, sys
from playwright.sync_api import sync_playwright
REPO = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/outputs/fm-sample'); OUT.mkdir(parents=True, exist_ok=True)
SEC = float(sys.argv[2]) if len(sys.argv) > 2 else 0
IDS = sys.argv[3:] or ['title', 'field', 'battle', 'boss']
JS = """async (id) => { const r = await KyuFM.render(KYU_FM_SONGS[id]); const d = r.buffer.getChannelData(0), n = d.length;
  const i16 = new Int16Array(n); for (let i = 0; i < n; i++) i16[i] = Math.max(-32768, Math.min(32767, Math.round(d[i] * 32767)));
  let s = ''; const u8 = new Uint8Array(i16.buffer); for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
  // つなぎ目：最後→最初の差 と、ふつうのとなりどうしの差（99.9%点・最大）
  const diffs = new Float32Array(n - 1); for (let i = 1; i < n; i++) diffs[i - 1] = Math.abs(d[i] - d[i - 1]); const so = Array.from(diffs).sort((a, b) => a - b);
  // つなぎ目の本当の確かめ：2周ぶんの長さの曲（同じ曲を2回ならべた）を ふつうに書き出し、そのまん中（1周目の終わり→2周目の頭）と ループのつなぎ目を くらべる
  const S = KYU_FM_SONGS[id], B = S.bars, dbl = v => Array.isArray(v) ? (v.length === B ? v.concat(v) : v) : v, S2 = Object.assign({}, S, { bars: B * 2 });
  ['chords', 'mel', 'counter', 'bass', 'pad', 'arp', 'drums'].forEach(k => { if (S[k] !== undefined) S2[k] = dbl(S[k]); }); if (S.crashAt) S2.crashAt = S.crashAt.concat(S.crashAt.map(x => x + B));
  const rf = await KyuFM.render(S, { fixedNoise: true }), df = rf.buffer.getChannelData(0), r2 = await KyuFM.render(S2, { fixedNoise: true, loopFrames: 2 * n }), d2 = r2.buffer.getChannelData(0); let e = 0, rms = 0; const W = 2000;
  for (let j = -W; j < W; j++) { const a = df[(j + n) % n], b2 = d2[n + j]; e = Math.max(e, Math.abs(a - b2)); rms += a * a; }
  const cont = { seamLoop: [d[n - 1], d[0]], seamContinuous: [d2[n - 1], d2[n]], maxDiffAround: e, rmsAround: Math.sqrt(rms / (2 * W)) };
  return { cont, b64: btoa(s), sr: r.buffer.sampleRate, n, stats: r.stats, seam: Math.abs(d[0] - d[n - 1]), p999: so[Math.floor(so.length * 0.999)], p50: so[Math.floor(so.length * 0.5)], max: so[so.length - 1] }; }"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.set_content('<html><body></body></html>')
    pg.add_script_tag(path=str(REPO / 'js' / 'kyu-fm.js')); pg.add_script_tag(path=str(REPO / 'js' / 'fm-songs.js'))
    for i in IDS:
        r = pg.evaluate(JS, i); raw = base64.b64decode(r['b64']); n = r['n']; sr = r['sr']
        loop = struct.unpack('<%dh' % n, raw)
        reps = 2 if SEC <= 0 else max(1, math.ceil(SEC * sr / n))
        data = list(loop) * reps
        if SEC > 0: data = data[:int(SEC * sr)]
        if SEC > 0:   # 抜き出しの最後は 2 秒で 小さく
            f = int(2 * sr)
            for k in range(f): data[-f + k] = int(data[-f + k] * (1 - k / f))
        wav = OUT / ('kyuppoke-%s.wav' % i)
        with open(wav, 'wb') as fh:
            body = struct.pack('<%dh' % len(data), *data)
            fh.write(b'RIFF' + struct.pack('<I', 36 + len(body)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, sr, sr * 2, 2, 16) + b'data' + struct.pack('<I', len(body)) + body)
        m4a = OUT / ('kyuppoke-%s.m4a' % i)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav), '-ar', '44100', '-c:a', 'aac', '-b:a', '128k', str(m4a)], check=True)
        wav.unlink()
        vd = subprocess.run(['ffmpeg', '-i', str(m4a), '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
        file_peak = float(vd.split('max_volume:')[1].split('dB')[0]); file_mean = float(vd.split('mean_volume:')[1].split('dB')[0])
        pk = max(abs(x) for x in loop) / 32767
        st = r['stats']
        bf = round(st['sec'] / st['bars'] * sr); bnd = max(max(abs(loop[k * bf + j] - loop[k * bf + j - 1]) for j in range(-2, 3)) for k in range(1, st['bars'])) / 32767
        res[i] = dict(seam_vs_continuous_maxdiff=round(r['cont']['maxDiffAround'], 5), seam_rms=round(r['cont']['rmsAround'], 4), file_peak_db=file_peak, file_mean_db=file_mean, bar_boundary_max=round(bnd, 4), sec=round(st['sec'], 2), bars=st['bars'], bpm=st['bpm'], peak_dbfs=round(20 * math.log10(pk), 2), maxVoices=st['maxVoices'], stolen=st['stolen'], dropped=st['dropped'],
                      seam=round(r['seam'], 4), step_p50=round(r['p50'], 4), step_p999=round(r['p999'], 4), step_max=round(r['max'], 4), render_ms=st['ms'], preview=str(m4a), preview_sec=round(len(data) / sr, 1))
        print(i, json.dumps(res[i], ensure_ascii=False), flush=True)
    b.close()
bad = [k for k, v in res.items() if v['peak_dbfs'] > -1 or v['maxVoices'] > 6 or v['seam_vs_continuous_maxdiff'] > 0.01 or v['file_peak_db'] > -1]
print('OK' if not bad else 'NG ' + ','.join(bad))
(OUT / 'stats.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
sys.exit(1 if bad else 0)
