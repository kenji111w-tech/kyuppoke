/* キュッポケ：FM 音源の曲（KYUPPO WORKS kyu-fm.js 用）。4曲とも 新しく作ったオリジナル（既存の曲のメロディ・進行は使っていない）
   書き方は /home/claude/brand/fm/README.md の「曲のデータ」。1曲 1分〜1分半で ループ。
   title  ：ポケットの空（はじまりの空）   D メジャー  96 BPM・32小節＝80.0 秒  … 雄大で 少しせつない（ホーム）
   field  ：草原のたび                     F メジャー 120 BPM・40小節＝80.0 秒  … 明るい冒険（メニュー・面えらび など）
   battle ：ころりん勝負                   E マイナー 152 BPM・48小節＝75.8 秒  … 走る・せめる（ふつうの面）
   boss   ：影の門                         C マイナー 138 BPM・40小節＝69.6 秒  … 劇的で 張りつめた（ボス面）  */
(function (root) {
  'use strict';
  function rep(a, n) { var o = []; for (var i = 0; i < n; i++) o = o.concat(a); return o; }   // 配列をくり返す
  function fill(x, n) { var o = []; for (var i = 0; i < n; i++) o.push(x); return o; }        // 同じものを n 小節

  var SONGS = {};

  // ------------------------------------------------------------------
  // title「ポケットの空」 D メジャー 96 BPM。前奏 4・A 8・B 8（せつなく）・C 8（いちばん高く）・むすび 4
  // ------------------------------------------------------------------
  SONGS.title = {
    name: 'ポケットの空', bpm: 96, bars: 32,
    chords: [
      'D', 'Bm', 'G', 'A',
      'D,A/C#', 'Bm,F#m', 'G,D/F#', 'Em,A', 'D,A/C#', 'Bm,G', 'Em,A', 'D',
      'Bm', 'G', 'A7', 'D', 'Bm,Bm/A', 'G,Em', 'Em,A', 'Asus4,A',
      'D', 'A', 'G', 'D,D/F#', 'G,Em', 'A,A7', 'Bm,E', 'Gmaj7,A',
      'Bm,F#m', 'G', 'Em,Asus4', 'A'],
    mel: [
      'A4 - D5 - F#5 - A5 -', 'B5 - - - F#5 - D5 -', 'G5 - - E5 D5 - B4 -', 'A4 - - - - - . .',
      'F#5 - - E5 D5 - A4 -', 'B4 - C#5 D5 E5 - - -', 'D5 - B4 - G5 - F#5 E5', 'E5 - - - . . A4 -',
      'F#5 - - E5 D5 - A5 -', 'B5 - A5 G5 F#5 - D5 -', 'E5 - F#5 G5 A5 - C#5 -', 'D5 - - - - - . .',
      'B4 - D5 F#5 A5 - G5 F#5', 'G5 - - F#5 E5 - D5 -', 'C#5 - E5 G5 B5 - A5 G5', 'F#5 - - - - - . .',
      'B4 - D5 F#5 B5 - A5 G5', 'G5 - F#5 E5 E5 - D5 C#5', 'D5 - E5 F#5 E5 - - D5', 'C#5 - - - A4 - - -',
      'D6! - - A5 F#5 - D5 -', 'E5 - F#5 G5 A5 - - -', 'B5 - - A5 G5 - F#5 G5', 'A5 - - - D5 - - -',
      'G5 - F#5 E5 D5 - B4 -', 'C#5 - D5 E5 A5 - G5 -', 'F#5 - E5 D5 E5 - B4 C#5', 'D5 - - - - - . .',
      'B4 - - D5 C#5 - A4 -', 'G4 - B4 D5 G5 - F#5 E5', 'F#5 - - D5 E5 - - -', 'C#5 - - - E5 - - -'],
    bass: [].concat(
      fill('R---------------', 4),
      fill('R-----R-5-------', 8),
      fill('R-----R-R-----5-', 8),
      fill('R---R-O-R---R-O-', 8),
      fill('R-------5-------', 4)),
    pad: [].concat(fill('P-------P-------', 4), fill('p-------p-------', 8), fill('P-------P-------', 20)),
    arp: [].concat(fill('0.1.2.3.4.3.2.1.', 4), fill(null, 8), fill('0..1..2.3..2..1.', 8), fill('0.1.2.3.4.3.2.1.', 8), fill('0...1...2...3...', 4)),
    drums: [].concat(
      fill('k...............', 4),
      fill('k.h.h.h.s.h.h.h.', 8),
      fill('k.h.h.h.s.h.h.hk', 8),
      fill('k.h.k.h.s.h.k.hh', 8),
      fill('k.......s.......', 4)),
    fill: 'k.h.s.h.t.t.t.tT', fillEvery: 8,
    crashAt: [0, 4, 12, 20, 28]
  };

  // ------------------------------------------------------------------
  // field「草原のたび」 F メジャー 120 BPM。A 8・A' 8・B 8・C 8（短調で冒険）・D 8（もりあがって頭へ）
  // ------------------------------------------------------------------
  SONGS.field = {
    name: '草原のたび', bpm: 120, bars: 40,
    chords: [
      'F', 'C/E', 'Dm', 'Bb,C', 'F', 'Am', 'Bb', 'C',
      'F', 'C/E', 'Dm', 'Bb,C', 'Gm', 'C7', 'F', 'F',
      'Bb', 'C', 'Am', 'Dm', 'Gm', 'C', 'F,Dm', 'G,C',
      'Dm', 'Bb', 'F', 'C', 'Dm', 'Bb', 'Gm', 'A',
      'Bb', 'C', 'Am', 'Dm', 'Gm', 'Bb', 'C', 'C'],
    mel: [
      'C5 F5 - A5 G5 F5 E5 F5', 'G5 - C5 - E5 - G5 -', 'A5 - F5 D5 F5 A5 G5 F5', 'D5 - - E5 F5 - G5 -',
      'C5 F5 - A5 C6 - A5 F5', 'E5 - C5 - A4 C5 E5 A5', 'G5 F5 D5 - Bb4 D5 F5 Bb5', 'A5 - G5 - - - . .',
      'C5 F5 - A5 G5 F5 E5 F5', 'G5 - C5 - E5 - G5 -', 'A5 - F5 D5 F5 A5 G5 F5', 'D5 - - E5 F5 - G5 -',
      'Bb5 - A5 G5 F5 - D5 Bb4', 'C5 - E5 G5 Bb5 - A5 G5', 'A5 - - F5 C5 - F5 -', 'F5 - - - . . C5 D5',
      'D5 - F5 - Bb5 - A5 G5', 'G5 - E5 - C5 - E5 G5', 'A5 - - G5 E5 - C5 -', 'D5 - F5 A5 D6 - C6 A5',
      'Bb5 - A5 G5 D5 - G5 Bb5', 'C6 - Bb5 A5 G5 - E5 -', 'F5 - A5 C6 D6 - C6 A5', 'B5 - G5 D5 E5 - - -',
      'D5 - A4 D5 F5 - E5 D5', 'F5 - D5 F5 Bb5 - A5 G5', 'A5 - C6 - A5 F5 C5 F5', 'G5 - - E5 C5 - - -',
      'D5 - A4 D5 F5 - A5 D6', 'D6 - C6 Bb5 F5 - D5 F5', 'G5 - Bb5 D6 G5 - Bb5 -', 'A5 - C#6 - E6 - . .',
      'D6 - Bb5 F5 D5 - F5 Bb5', 'C6 - G5 E5 C5 - E5 G5', 'A5 - E5 C5 A4 - C5 E5', 'F5 - D5 A4 D5 F5 A5 D6',
      'D6 - Bb5 G5 D5 - G5 Bb5', 'F5 - D5 Bb4 D5 F5 Bb5 D6', 'C6 - - Bb5 A5 - G5 F5', 'E5 - - - . . . .'],
    bass: [].concat(
      fill('R-.R5-O-R-.R5-O-', 16),
      fill('R-O-R-O-5-O-R-O-', 8),
      fill('R-R-R-R-R-R-R-RO', 8),
      fill('R-.R5-O-R-.R5-O-', 8)),
    pad: [].concat(fill('p-------p-------', 8), fill(null, 8), fill('P-------P-------', 8), fill('P---------------', 8), fill('P-------P-------', 8)),
    arp: [].concat(fill(null, 8), fill('0.1.2.3.4.3.2.1.', 8), fill('0...2...3...2...', 8), fill('0.1.2.1.0.1.2.1.', 8), fill('0.1.2.3.4.5.6.5.', 8)),
    drums: [].concat(
      fill('k.h.s.h.k.k.s.h.', 16),
      fill('k.h.s.h.k.h.s.hh', 8),
      fill('k.k.s.h.k.k.s.hm', 8),
      fill('k.h.s.h.k.k.s.h.', 8)),
    fill: 'k.h.s.h.t.t.t.T.', fillEvery: 8,
    crashAt: [0, 16, 24, 32]
  };

  // ------------------------------------------------------------------
  // battle「ころりん勝負」 E マイナー 152 BPM。リフ 4・A 8・A' 8・B 8・C 8（長調で明るく）・D 8（張りつめて）・リフ 4
  // ------------------------------------------------------------------
  var RIFF = ['E5 . E5 B4 E5 . G5 F#5', 'E5 . C5 . G4 . C5 D5', 'D5 . A4 D5 F#5 . E5 D5', 'D#5 . F#5 . B5 - A5/G5 F#5/D#5'];
  var BA = ['E5 - - B4 E5 F#5 G5 A5', 'B5 - A5 G5 F#5 - E5 -', 'G5 - - E5 C5 E5 G5 C6', 'A5 - - F#5 D5 - F#5 A5'];
  SONGS.battle = {
    name: 'ころりん勝負', bpm: 152, bars: 48,
    chords: [
      'Em', 'C', 'D', 'B',
      'Em', 'Em', 'C', 'D', 'Em', 'Em', 'Am', 'B',
      'Em', 'Em', 'C', 'D', 'G', 'D/F#', 'C', 'B',
      'Am', 'D', 'G', 'Em', 'Am', 'D', 'C', 'B',
      'C', 'D', 'Bm', 'Em', 'C', 'D', 'E', 'E',
      'Am', 'B', 'Em', 'C', 'Am', 'B', 'C', 'B',
      'Em', 'C', 'D', 'B'],
    mel: [].concat(RIFF,
      BA, ['G5 - F#5 E5 B5 - - G5', 'E6 - D6 B5 G5 - E5 G5', 'A5 - C6 - E6 - D6 C6', 'B5 - - - D#5 - F#5 -'],
      BA, ['B5 - D6 - G5 - B5 D6', 'C6 - B5 A5 F#5 - D5 -', 'E5 - G5 C6 E6 - D6 C6', 'B5 - - - - - . .'],
      ['C6 - B5 A5 E5 - A5 C6', 'D6 - C6 A5 F#5 - D5 F#5', 'G5 - A5 B5 D6 - B5 G5', 'E5 - F#5 G5 B5 - - -',
       'C6 - B5 A5 E6 - C6 A5', 'F#5 - A5 D6 F#6 - E6 D6', 'E6 - D6 C6 G5 - E5 C5', 'D#5 - F#5 - A5 - B5 -'],
      ['G5 - - E5 C5 - E5 G5', 'A5 - - F#5 D5 - F#5 A5', 'B5 - D6 - F#6 - D6 B5', 'G5 - - - E5 - - -',
       'C6 - B5 C6 E6 - C6 G5', 'D6 - C#6 D6 F#6 - D6 A5', 'G#5 - B5 - E6 - D6 B5', 'G#5 - - - - - . .'],
      ['A5 . A5 C6 B5 . A5 E5', 'F#5 . F#5 A5 D#5 . F#5 B4', 'E5 . G5 B5 E6 - D6 B5', 'C6 - G5 E5 C5 - E5 G5',
       'A5/B5 C6/B5 A5 E5 A5 - C6 -', 'B5/C6 D#6/C6 B5 F#5 D#5 - F#5 -', 'G5 - E5 C5 G5 - C6 -', 'B5 - - - F#5 - D#5 -'],
      RIFF),
    bass: [].concat(
      fill('R-.RR-.RR-.RR-R-', 4),
      fill('R-R-O-R-R-R-O-R-', 16),
      fill('R-O-R-O-R-O-R-O-', 8),
      fill('R-R-R-R-5-5-O-O-', 8),
      fill('RRR-RRR-RRR-R-O-', 8),
      fill('R-.RR-.RR-.RR-R-', 4)),
    pad: [].concat(fill(null, 4), fill('p-------p-------', 16), fill('P-------P-------', 16), fill('P---------------', 8), fill(null, 4)),
    arp: [].concat(fill(null, 4), fill('0.3.1.3.2.3.1.3.', 16), fill('0123012301230123', 8), fill('0.1.2.3.2.1.0.1.', 8), fill('0.0.1.1.2.2.3.3.', 8), fill(null, 4)),
    drums: [].concat(
      fill('k..k..k.s..k..k.', 4),
      fill('x.h.S.hmk.x.S.hm', 16),
      fill('k.h.s.h.k.k.s.h.', 16),
      fill('kkh.S.hkk.hkS.hh', 8),
      fill('k..k..k.s..k..k.', 4)),
    fill: 'k.s.s.k.ssssSSSS', fillEvery: 8,
    crashAt: [0, 4, 20, 28, 36, 44]
  };

  // ------------------------------------------------------------------
  // boss「影の門」 C マイナー 138 BPM。前奏 4・A 8・A' 8・B 8（きざんで）・C 8（いちばん高く 叫ぶ）・むすび 4
  // ------------------------------------------------------------------
  var BS = ['C5 - - G4 C5 D5 Eb5 -', 'Eb5 - D5 C5 Ab4 - C5 -', 'F5 - - Eb5 D5 - C5 Ab4', 'B4 - - - D5 - G5 -'];
  SONGS.boss = {
    name: '影の門', bpm: 138, bars: 40,
    chords: [
      'Cm', 'Cm', 'Ab', 'G',
      'Cm', 'Ab', 'Fm', 'G', 'Cm', 'Ab', 'Db', 'G',
      'Cm', 'Ab', 'Fm', 'G', 'Eb', 'Bb', 'Ab', 'G',
      'Fm', 'Cm', 'Fm', 'G', 'Ab', 'Eb', 'Fm', 'G',
      'Ab', 'Bb', 'Gm', 'Cm', 'Ab', 'Bb', 'Bdim', 'G',
      'Cm', 'Db', 'Cm', 'G'],
    mel: [].concat(
      ['C5 - - - . . G4 Ab4', 'B4 - - - . . G4 -', 'C5 - Eb5 - Ab5 - G5 -', 'F5 - Eb5 - D5 - B4 -'],
      BS, ['C6 - - G5 Eb5 - C5 Eb5', 'Ab5 - G5 F5 Eb5 - C5 -', 'Db5 - F5 Ab5 Db6 - C6 Ab5', 'B5 - - - G5 - D5 B4'],
      BS, ['Bb5 - G5 Eb5 G5 - Bb5 -', 'D6 - C6 Bb5 F5 - D5 F5', 'Eb5 - C5 Ab4 C5 Eb5 Ab5 C6', 'B5 - - - - - . .'],
      ['F5 . F5 Ab5 C6 - Ab5 F5', 'G5 . G5 Eb5 C5 - Eb5 G5', 'Ab5 . Ab5 C6 F6 - Eb6 C6', 'D6 - B5 - G5 - D5 -',
       'Eb6 - C6 Ab5 Eb5 - Ab5 C6', 'Bb5 - G5 Eb5 Bb4 - Eb5 G5', 'Ab5 - G5 F5 C5 - F5 Ab5', 'G5 - - - B4 - D5 -'],
      ['C6! - - Eb6 C6 - Ab5 -', 'D6! - - F6 D6 - Bb5 -', 'Bb5 - G5 D5 G5 - Bb5 D6', 'C6 - - - G5 - Eb5 -',
       'Eb6 - D6 C6 Ab5 - C6 Eb6', 'F6 - Eb6 D6 Bb5 - D6 F6', 'F6 - D6 B5 Ab5 - F5 D5', 'G5 - - - - - . .'],
      ['C5 - - - Eb5 - D5 C5', 'Db5 - - - F5 - Eb5 Db5', 'C5 - G4 - C5 - Eb5 -', 'D5 - - - B4 - - -']),
    bass: [].concat(
      fill('R-------R-------', 4),
      fill('R-R-R-R-R-R-R-RO', 16),
      fill('R.RR.RR.R.RR.RR.', 8),
      fill('R-O-R-O-R-O-R-O-', 8),
      fill('R---R---R---L---', 4)),
    pad: [].concat(fill('P---------------', 4), fill('P-------P-------', 8), fill('p-------p-------', 8), fill(null, 8), fill('P-------P-------', 8), fill('P---------------', 4)),
    arp: [].concat(fill(null, 4), fill('0...1...2...1...', 8), fill('0.1.2.1.0.1.2.1.', 8), fill('0123012301230123', 8), fill('0.1.2.3.4.3.2.1.', 8), fill('0.......1.......', 4)),
    drums: [].concat(
      fill('k.......k...s...', 4),
      fill('k.h.s.h.k.hks.h.', 16),
      fill('kkh.s.hkk.hks.hh', 8),
      fill('x.x.S.x.x.x.S.xS', 8),
      fill('k...s...k...s.t.', 4)),
    fill: 'k.s.s.s.t.t.TTTT', fillEvery: 8,
    crashAt: [0, 4, 20, 28, 36]
  };

  root.KYU_FM_SONGS = SONGS;
})(typeof window !== 'undefined' ? window : this);
