# キュッポケ（ころりんポケット）オリジナル曲 3つ（作曲・編曲・音づくり：すべてこのファイルと synth.py で。サンプル素材なし）
# 使い方：python3 kyuppoke_tracks.py [field battle boss]   → out/kyuppoke-*.wav
#   field  ＝「ころころ 草原のたび」  G メジャー 120 BPM 32小節（64.0 秒）  ホーム・タイトル・メニュー（もとの「のんびり」の場所）
#   battle ＝「ポケットの ぼうけん」  A メジャー 132 BPM 32小節（58.2 秒）  ふつうの面（もとの「ワクワク」の場所）
#   boss   ＝「巨大な 影の門」        E マイナー 168 BPM 40小節（57.1 秒）  ボス面。勇ましい RPG のボス戦「風」（型だけのオマージュ・曲は新作）
# どれも 前奏なしで 頭から切れ目なくループ（曲の余韻を ループの頭に重ねる）
import sys, os, time
from synth import Song, midi, master, write_wav, SR
from tracks import chord, OUT


def low(c, top='E3'):
    root, tones = chord(c, 3)
    if root > midi(top):
        root -= 12; tones = [t - 12 for t in tones]
    return root, tones


def field():
    S = Song(120, 32 * 4)
    prog = ['G', 'D', 'Em', 'C', 'G', 'D', 'C', 'D',
            'Em', 'C', 'G', 'D', 'Em', 'C', 'Am', 'D',
            'G', 'D', 'Em', 'C', 'G', 'D', 'C', 'G',
            'C', 'D', 'Bm', 'Em', 'C', 'D', 'Am', 'D7']
    for bar, c in enumerate(prog):
        b0 = bar * 4; sec = bar // 8
        root, tones = low(c)
        # ギター風：うら拍のきざみ
        for k in range(4):
            for j, m in enumerate(sorted(t + 12 for t in tones[:3])):
                S.note('gtr', 'pluck', b0 + k + 0.5 + j * 0.014, 0.32, m, 0.42 if k % 2 else 0.5)
        # ベース：1・3拍＋歩く音
        for bt, off, v in ((0, 0, 0.9), (1.5, 7, 0.55), (2, 0 if sec % 2 == 0 else 12, 0.75), (3, 7, 0.6)):
            S.note('bass', 'pickbass', b0 + bt, 0.45, root - 12 + off + (12 if root < midi('C3') else 0), v)
        # やわらかい弦
        for m in tones[:3]:
            S.note('pad', 'strings', b0, 4.0, m + 12, 0.28, bright=0.2, att=0.5)
        # マレットのアルペジオ（B・C）
        if sec in (1, 3):
            up = sorted(t + 24 for t in tones[:3])
            for k, m in enumerate((up + [up[0] + 12] + up[::-1] + [up[0]])[:8]):
                S.note('mal', 'mallet', b0 + k * 0.5, 0.45, m, 0.36 if k % 2 else 0.46)
        # ドラム
        S.hit('drm', 'softkick', b0, 0.85); S.hit('drm', 'softkick', b0 + 2, 0.7)
        if sec >= 1:
            S.hit('drm', 'clap', b0 + 1, 0.42); S.hit('drm', 'clap', b0 + 3, 0.48)
        for k in range(8):
            S.hit('shk', 'shaker', b0 + k * 0.5, 0.55 if k % 2 else 0.3)
        if bar % 8 == 7:
            S.hit('drm', 'rim', b0 + 3.5, 0.7); S.hit('drm', 'rim', b0 + 3.75, 0.55)
    A = ('B4/1 D5/1 G5/1.5 F#5/.5 E5/1 D5/1 A4/2 '
         'B4/1 E5/1 G5/1 F#5/.5 E5/.5 E5/2 C5/1 r/1 '
         'B4/1 D5/1 G5/1 A5/.5 B5/.5 A5/1.5 F#5/.5 D5/2 ')
    A1 = A + 'E5/1 G5/1 C5/1 E5/1 D5/3 r/1'
    A2 = A + 'E5/1 G5/1 F#5/1 A5/1 G5/3 r/1'
    B = ('G4/1.5 A4/.5 B4/2 C5/1 B4/.5 A4/.5 G4/2 B4/1.5 C5/.5 D5/2 A4/3 r/1 '
         'G4/1.5 A4/.5 B4/1 E5/1 E5/1.5 D5/.5 C5/2 C5/1 B4/1 A4/1 C5/1 D5/2 F#4/1 A4/1')
    C = ('E5/.5 G5/.5 C6/1 B5/.5 A5/.5 G5/1 F#5/.5 A5/.5 D6/1 C6/.5 B5/.5 A5/1 B5/1 F#5/1 D5/1 F#5/1 G5/2 E5/2 '
         'E5/.5 G5/.5 C6/1 B5/.5 A5/.5 G5/1 A5/.5 B5/.5 C6/1 B5/.5 A5/.5 F#5/1 E5/1 A5/1 G5/1 E5/1 F#5/1.5 E5/.5 D5/1 C5/1')
    S.line('lead', 'reed', 0, A1, 0.8, legato=0.92, kind='flute')
    S.line('lead', 'whistle', 8 * 4, B, 0.75, legato=0.93)
    S.line('lead2', 'marimba', 8 * 4, B, 0.3, transpose=-12, legato=0.9)
    S.line('lead', 'reed', 16 * 4, A2, 0.75, legato=0.92, kind='flute')
    S.line('glk', 'glock', 16 * 4, A2, 0.35, transpose=12)
    S.line('lead2', 'marimba', 24 * 4, C, 0.8, legato=0.9)
    S.line('lead', 'reed', 24 * 4, C, 0.35, transpose=-12, legato=0.92, kind='flute')
    for bar in (7, 15, 23, 31):
        S.line('glk', 'glock', bar * 4 + 2, 'D6/.25 G6/.25 B6/.25 D7/.25', 0.35)
    x = S.mix({'gtr': 0.55, 'bass': 0.65, 'pad': 0.5, 'mal': 0.9, 'drm': 0.55, 'shk': 1.2, 'lead': 0.95, 'lead2': 0.9, 'glk': 0.8},
              {'gtr': 0.2, 'bass': 0.05, 'pad': 0.4, 'mal': 0.4, 'drm': 0.1, 'shk': 0.1, 'lead': 0.35, 'lead2': 0.3, 'glk': 0.45},
              rev_time=2.0, rev_gain=0.38)
    return master(x, drive=1.3), 0.0


def battle():
    S = Song(132, 32 * 4)
    prog = ['A', 'E', 'F#m', 'D', 'A', 'E', 'D', 'E',
            'F#m', 'D', 'A', 'E', 'F#m', 'D', 'Bm', 'E',
            'D', 'E', 'C#m', 'F#m', 'D', 'E', 'A', 'A',
            'D', 'E', 'F#m', 'D', 'Bm', 'C#m', 'D', 'E7']
    for bar, c in enumerate(prog):
        b0 = bar * 4; sec = bar // 8
        root, tones = low(c)
        # ベース：8分（ルート・オクターブ）
        for k, off in enumerate([0, 0, 12, 0, 7, 0, 12, 7]):
            S.note('bass', 'bass', b0 + k * 0.5, 0.4, root - 12 + off + (12 if root < midi('C3') else 0), 0.9 if k % 2 == 0 else 0.65, bright=0.45)
        # 弦の8分きざみ（はずむ）
        hi = sorted(t + 12 for t in tones[:3])
        for k in range(8):
            if sec != 2:
                S.note('str', 'stacc', b0 + k * 0.5, 0.25, hi[[0, 2, 1, 2][k % 4]], 0.5 if k % 2 else 0.65, bright=0.6)
        if sec == 2:
            for m in hi:
                S.note('legato', 'strings', b0, 4.0, m, 0.5, bright=0.6, att=0.2)
                S.note('legato', 'strings', b0, 4.0, m + 12, 0.35, bright=0.6, att=0.2)
        # 金管のアクセント（A・D の頭）
        if sec in (0, 3) and bar % 2 == 0:
            for m in hi:
                S.note('brass', 'brass', b0, 0.4, m, 0.6, bright=0.6)
                S.note('brass', 'brass', b0 + 1.5, 0.4, m, 0.5, bright=0.6)
        if sec == 1:
            for m in hi:
                S.note('brass2', 'brass', b0, 1.8, m, 0.38, bright=0.3, att=0.08)
        # ギター風のうら拍
        for k in range(4):
            for j, m in enumerate(hi):
                S.note('gtr', 'pluck', b0 + k + 0.5 + j * 0.01, 0.22, m + 12, 0.32)
        # ドラム
        S.hit('drm', 'kick', b0, 0.9); S.hit('drm', 'kick', b0 + 2, 0.8)
        if sec in (1, 3): S.hit('drm', 'kick', b0 + 2.5, 0.55)
        S.hit('drm', 'snare', b0 + 1, 0.7); S.hit('drm', 'snare', b0 + 3, 0.75)
        for k in range(8):
            S.hit('drm', 'hat', b0 + k * 0.5, 0.55 if k % 2 == 0 else 0.35)
        if bar % 4 == 3:
            for k in range(4):
                S.hit('drm', 'tom', b0 + 3 + k * 0.25, 0.45 + 0.1 * k)
        if bar % 8 == 0:
            S.hit('perc', 'crash', b0, 0.6)
    A = ('E5/.5 A5/.5 r/.5 A5/.5 B5/.5 C#6/.5 B5/1 G#5/.5 E5/.5 r/.5 E5/.5 B5/2 '
         'A5/.5 F#5/.5 r/.5 F#5/.5 C#6/1 B5/.5 A5/.5 F#5/2 A5/1 F#5/1 '
         'E5/.5 A5/.5 r/.5 A5/.5 B5/.5 C#6/.5 E6/1 D6/.5 C#6/.5 B5/.5 G#5/.5 B5/2 '
         'A5/.5 F#5/.5 A5/.5 D6/.5 C#6/1 A5/1 B5/3 r/1')
    B = ('C#5/1.5 D5/.5 E5/2 F#5/1.5 E5/.5 D5/2 E5/1 C#5/1 A4/1 C#5/1 B4/3 r/1 '
         'C#5/1.5 D5/.5 E5/1 A5/1 F#5/1.5 G#5/.5 A5/2 B5/1 A5/1 F#5/1 D5/1 E5/2 G#5/1 B5/1')
    C = ('A5/2 F#5/1 A5/1 B5/2 G#5/1 E5/1 C#6/2 B5/1 G#5/1 A5/3 C#6/1 '
         'D6/2 C#6/1 B5/1 B5/1.5 C#6/.5 D6/2 C#6/4 r/2 E5/.5 A5/.5 C#6/.5 E6/.5')
    D = ('F#5/.5 A5/.5 D6/.5 A5/.5 F#5/.5 A5/.5 D6/.5 E6/.5 E6/.5 B5/.5 G#5/.5 B5/.5 E6/1 D6/1 '
         'C#6/.5 A5/.5 F#5/.5 A5/.5 C#6/1 B5/1 A5/.5 F#5/.5 D5/.5 F#5/.5 A5/2 '
         'B5/.5 D6/.5 B5/.5 F#5/.5 D5/1 F#5/1 G#5/.5 C#6/.5 G#5/.5 E5/.5 C#5/1 E5/1 '
         'F#5/1 A5/1 D6/1 C#6/1 B5/1 G#5/1 E5/1 D5/1')
    S.line('lead', 'marimba', 0, A, 0.9, legato=0.9)
    S.line('lead2', 'whistle', 0, A, 0.35, transpose=-12, legato=0.85)
    S.line('blead', 'brass', 8 * 4, B, 0.85, legato=0.93, bright=0.6)
    S.line('blead', 'brass', 8 * 4, B, 0.45, transpose=-12, legato=0.93, bright=0.4)
    S.line('slead', 'strings', 16 * 4, C, 0.75, legato=0.98, bright=0.75, att=0.05)
    S.line('blead', 'brass', 16 * 4, C, 0.4, transpose=-12, legato=0.95, bright=0.4)
    S.line('lead', 'marimba', 24 * 4, D, 0.9, legato=0.9)
    S.line('glk', 'glock', 24 * 4, D, 0.3, transpose=12)
    x = S.mix({'bass': 0.6, 'str': 0.55, 'legato': 0.45, 'brass': 0.4, 'brass2': 0.35, 'gtr': 0.35, 'drm': 0.5, 'perc': 0.45,
               'lead': 1.0, 'lead2': 0.6, 'blead': 0.7, 'slead': 0.65, 'glk': 0.7},
              {'bass': 0.05, 'str': 0.2, 'legato': 0.4, 'brass': 0.25, 'brass2': 0.3, 'gtr': 0.15, 'drm': 0.1, 'perc': 0.3,
               'lead': 0.3, 'lead2': 0.3, 'blead': 0.3, 'slead': 0.4, 'glk': 0.45},
              rev_time=1.8, rev_gain=0.35)
    return master(x, drive=1.6), 0.0


def boss():
    S = Song(168, 40 * 4)
    prog = ['Em', 'Em', 'C', 'D', 'Em', 'Em', 'C', 'B',
            'Em', 'C', 'G', 'D', 'Em', 'C', 'Am', 'B',
            'C', 'D', 'Bm', 'Em', 'C', 'D', 'B', 'B7',
            'Am', 'D', 'G', 'C', 'Am', 'Em', 'F#', 'B',
            'Em', 'F', 'Em', 'F', 'C', 'D', 'B', 'B']
    for bar, c in enumerate(prog):
        b0 = bar * 4; sec = bar // 8
        root, tones = low(c, 'D#3')
        # 走るベース：8分のオクターブ
        for k in range(8):
            S.note('bass', 'bass', b0 + k * 0.5, 0.42, root - 12 + (12 if k % 2 else 0), 0.95 if k % 2 == 0 else 0.7, bright=0.6)
        hi = [t + 12 for t in tones[:3]]
        # 16分の弦（S4 以外）
        if sec != 3:
            pat = [hi[0], hi[1], hi[2], hi[1], hi[0] + 12, hi[2], hi[1], hi[2]] * 2
            for k, m in enumerate(pat):
                S.note('str', 'stacc', b0 + k * 0.25, 0.2, m, 0.5 if k % 4 else 0.72, bright=0.75)
        else:
            for m in hi:
                S.note('legato', 'strings', b0, 4.0, m, 0.6, bright=0.6, att=0.15)
                S.note('legato', 'strings', b0, 4.0, m + 12, 0.45, bright=0.6, att=0.15)
                S.note('choir', 'choir', b0, 4.0, m, 0.75)
        # 金管のきざみ（S1・S5）：3・3・2
        if sec in (0, 4):
            for bt, d, v in ((0, 0.6, 0.95), (1.5, 0.6, 0.8), (3, 0.9, 0.9)):
                for m in hi:
                    S.note('brass', 'brass', b0 + bt, d, m, v, bright=0.75)
                S.note('lowb', 'lowbrass', b0 + bt, d, root, v * 0.85)
        if sec in (1, 2):
            for m in hi:
                S.note('brass2', 'brass', b0, 1.6, m, 0.42, bright=0.35, att=0.05)
                S.note('brass2', 'brass', b0 + 2.5, 1.2, m, 0.36, bright=0.35, att=0.05)
            S.note('lowb', 'lowbrass', b0, 3.8, root, 0.55)
        if sec == 2:
            for m in hi:
                S.note('choir', 'choir', b0, 4.0, m + 12, 0.45)
        # ドラム
        if sec != 4:
            for k in range(8):
                S.hit('drm', 'hat', b0 + k * 0.5, 0.65 if k % 2 == 0 else 0.4)
            S.hit('drm', 'kick', b0, 1.0); S.hit('drm', 'kick', b0 + 0.5, 0.6); S.hit('drm', 'kick', b0 + 2.5, 0.85)
            S.hit('drm', 'snare', b0 + 1, 0.9); S.hit('drm', 'snare', b0 + 3, 0.95)
            if bar % 4 == 3:
                for k in range(4):
                    S.hit('drm', 'snare', b0 + 3 + k * 0.25, 0.45 + 0.13 * k)
        else:
            S.hit('timp', 'taiko', b0, 1.0); S.hit('timp', 'taiko', b0 + 1.5, 0.7); S.hit('timp', 'taiko', b0 + 3, 0.85)
            S.hit('timp', 'timpG' if root % 12 in (11, 2, 7) else 'timpC', b0 + 2, 0.6)
            S.hit('drm', 'kick', b0, 0.8)
            for k in range(8):
                S.hit('drm', 'hat', b0 + k * 0.5, 0.35)
        if bar % 8 == 0:
            S.hit('perc', 'crash', b0, 0.85)
        if sec in (1, 2) and bar % 2 == 0:
            S.hit('timp', 'taiko', b0, 0.55)
    for k in range(16):
        S.hit('drm', 'orchsnare', 39 * 4 + k * 0.25, 0.2 + 0.7 * k / 16)
    R = ('E4/.5 E4/.5 B4/1 A4/1 G4/.5 F#4/.5 E4/2 r/1 D4/.5 E4/.5 '
         'G4/.5 G4/.5 E5/1 D5/1 C5/.5 B4/.5 A4/2 r/1 B4/.5 C5/.5 '
         'E4/.5 E4/.5 B4/1 A4/1 G4/.5 F#4/.5 E4/2 r/1 D4/.5 E4/.5 '
         'C5/.5 C5/.5 G5/1 F#5/1 E5/.5 D5/.5 D#5/4')
    S.line('lead', 'brass', 0, R, 0.85, legato=0.9, bright=0.55)
    S.line('lead', 'brass', 0, R, 0.55, transpose=-12, legato=0.9, bright=0.4)
    T1 = ('B4/1.5 E5/.5 F#5/.5 G5/1.5 G5/1 F#5/.5 E5/.5 C5/2 D5/1 G5/1 B5/1.5 A5/.5 F#5/3 D5/1 '
          'B4/1.5 E5/.5 F#5/.5 G5/1 A5/.5 B5/2 A5/.5 G5/.5 E5/1 C6/1 B5/1 A5/1 E5/1 D#5/2 F#5/1 B5/1')
    S.line('lead', 'brass', 8 * 4, T1, 0.95, legato=0.92, bright=0.6)
    S.line('lead', 'brass', 8 * 4, T1, 0.6, transpose=-12, legato=0.92, bright=0.4)
    T2 = ('E5/1 G5/1 C6/2 D6/1 C6/.5 B5/.5 A5/2 B5/1 F#5/1 D6/2 E6/3 B5/1 '
          'C6/1.5 B5/.5 A5/1 G5/1 F#5/1 A5/1 D6/1 C6/1 B5/4 A5/2 F#5/1 D#5/1')
    S.line('lead', 'brass', 16 * 4, T2, 0.95, legato=0.92, bright=0.85)
    S.line('lead', 'brass', 16 * 4, T2, 0.65, transpose=-12, legato=0.92, bright=0.5)
    S.line('lead2', 'strings', 16 * 4, T2, 0.5, transpose=12, legato=0.98, bright=0.7, att=0.03)
    T3 = 'E5/2 A5/2 F#5/2 D5/1 A5/1 B5/3 G5/1 E5/2 G5/2 A5/2 C6/2 B5/2 G5/1 E5/1 A#5/2 C#6/2 B5/4'
    S.line('lead', 'brass', 24 * 4, T3, 0.85, legato=0.97, bright=0.7, att=0.08)
    S.line('lead2', 'strings', 24 * 4, T3, 0.75, legato=1.0, bright=0.8, att=0.05)
    S.line('lead2', 'strings', 24 * 4, T3, 0.5, transpose=-12, legato=1.0, bright=0.5, att=0.05)
    M = ('E4/1 G4/1 F#4/1 B3/1 F4/1 A4/1 G4/1 C4/1 E4/1 G4/1 F#4/1 B3/1 F4/1 A4/1 G4/1 C4/1 '
         'C5/2 E5/2 D5/2 F#5/2 B4/2 D#5/2 F#5/2 A5/2')
    S.line('lead', 'brass', 32 * 4, M, 0.85, legato=0.9, bright=0.5)
    S.line('lead', 'brass', 32 * 4, M, 0.5, transpose=12, legato=0.9, bright=0.6)
    x = S.mix({'bass': 0.6, 'str': 0.75, 'legato': 0.55, 'choir': 0.8, 'brass': 0.6, 'brass2': 0.45, 'lowb': 0.6,
               'drm': 0.55, 'timp': 0.5, 'perc': 0.6, 'lead': 0.9, 'lead2': 0.55},
              {'bass': 0.05, 'str': 0.25, 'legato': 0.4, 'choir': 0.5, 'brass': 0.3, 'brass2': 0.3, 'lowb': 0.15,
               'drm': 0.12, 'timp': 0.35, 'perc': 0.3, 'lead': 0.35, 'lead2': 0.4},
              rev_time=2.2, rev_gain=0.4)
    return master(x, drive=2.0), 0.0


TRACKS = {'field': field, 'battle': battle, 'boss': boss}

if __name__ == '__main__':
    for name in sys.argv[1:] or TRACKS:
        t0 = time.time()
        x, intro = TRACKS[name]()
        write_wav(os.path.join(OUT, 'kyuppoke-' + name + '.wav'), x)
        print(name, '%.3fs' % (len(x) / SR), 'render %.1fs' % (time.time() - t0), flush=True)
