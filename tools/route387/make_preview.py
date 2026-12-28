#!/usr/bin/env python3
"""オーナーの確認版（claude.ai のページ）を作る：index.html（この枝の版）に「確認用のきりかえ」だけを足した別のファイル。
本物の index.html・ふつうの版の動きは変えない（このファイルを開いたときだけ）。
  ・製品モード（アプリのまね）：コイン・ルートを買う画面・ハート・広告のまね（見るボタンで 0.8 秒後に「見おわった」）。記録はふつうのブラウザ版とは別に保存（kp: で始まる名前）
  ・面を全部開く（確認用）・コイン +50（確認用）
  ・B 案の見本：線だけ（5）を「最初の一手」（さいしょに当たる所まで）の見せ方にする・買う画面に見本の絵
使い方: python3 tools/route387/make_preview.py [出力先]   （省略時 /tmp/kyuppoke-preview/index.html）
"""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/kyuppoke-preview/index.html')
s = (REPO / 'index.html').read_text(encoding='utf-8')
cheap = {r['id']: r['show'] for r in json.loads((HERE / 'survey_hint.json').read_text(encoding='utf-8')) if not r.get('none')}
PRE = r"""<script>/* 確認版だけ（本物の版にはない）：製品モードなどのきりかえ */
(function(){
  var g=function(k){ try{ return localStorage.getItem(k)==='1'; }catch(e){ return false; } };
  var P=g('kyuPrevProduct'), M=g('kyuPrevMock'), O=g('kyuPrevOpen');
  window.__kyuPreview={product:P, mock:M, open:O};
  if(P){ var ls=localStorage, pre='kp:';
    window.__kyuApp={ native:true, store:{ keys:function(){ var a=[]; for(var i=0;i<ls.length;i++){ var k=ls.key(i); if(k&&k.indexOf(pre)===0) a.push(k.slice(pre.length)); } return a; },
      getItem:function(k){ return ls.getItem(pre+k); }, setItem:function(k,v){ ls.setItem(pre+k,v); }, removeItem:function(k){ ls.removeItem(pre+k); }, flush:function(){ return Promise.resolve(); } },
      ads:{ ok:function(){ return true; }, start:function(){ return Promise.resolve({inited:true}); }, inter:function(){ return Promise.resolve({shown:false}); },
        reward:function(){ return new Promise(function(r){ var d=document.createElement('div'); d.textContent='（広告のまね）'; d.style.cssText='position:fixed;inset:0;z-index:99999;display:grid;place-items:center;background:rgba(0,0,0,.85);color:#fff;font:900 20px system-ui'; document.body.appendChild(d); setTimeout(function(){ d.remove(); r({shown:true,rewarded:true}); },800); }); } } };
    if(O){ window.__kyuDevOpen=true; window.__kyuGiftShow=true; }
    if(M){ window.__kyuRtSample=true; window.__kyuRtCheapLen=__CHEAP__; }
  }
  function ui(){
    var b=document.createElement('button'); b.type='button'; b.id='kyuPrevTab'; b.textContent=P?'確認版：製品モード':'確認版';
    b.style.cssText='position:fixed;left:0;bottom:calc(46% + env(safe-area-inset-bottom,0px));z-index:99998;writing-mode:vertical-rl;padding:10px 4px;border:0;border-radius:0 10px 10px 0;background:'+(P?'#ff4fd8':'#444')+';color:#fff;font:800 12px system-ui;opacity:.9';
    var p=document.createElement('div'); p.id='kyuPrevPanel'; p.hidden=true;
    p.style.cssText='position:fixed;left:8px;right:8px;bottom:12%;z-index:99999;max-width:420px;margin:auto;padding:14px;border-radius:14px;background:#1c1530;color:#fff;font:15px/1.5 system-ui;box-shadow:0 8px 30px rgba(0,0,0,.6)';
    function row(t,k,on,note){ return '<label style="display:flex;gap:10px;align-items:flex-start;margin:8px 0"><input type="checkbox" data-k="'+k+'"'+(on?' checked':'')+' style="width:22px;height:22px;flex:none"><span><b>'+t+'</b><br><small style="opacity:.8">'+note+'</small></span></label>'; }
    p.innerHTML='<b style="font-size:17px">確認版のきりかえ</b><br><small style="opacity:.8">本物の版にはありません。変えるとページを読みなおします。</small>'
      +row('製品モード（アプリのまね）','kyuPrevProduct',P,'コイン・ルートを買う画面・ハート・広告（まね）。記録はふつうの版とは別')
      +row('面を全部開く（確認用）','kyuPrevOpen',O,'製品モードのとき。15・38・66面などをすぐ見るため')
      +row('B案の見本：安いヒント「最初の一手」','kyuPrevMock',M,'製品モードのとき。「5コイン」の表示を、さいしょに当たる所までに切る・買う画面に見本の絵')
      +'<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px"><button type="button" id="kyuPrevCoin" style="min-height:44px;padding:0 14px">コイン +50（確認用）</button><button type="button" id="kyuPrevReset" style="min-height:44px;padding:0 14px">製品モードの記録を消す</button><button type="button" id="kyuPrevClose" style="min-height:44px;padding:0 14px">とじる</button></div>';
    document.body.appendChild(b); document.body.appendChild(p);
    b.onclick=function(){ p.hidden=!p.hidden; };
    p.querySelector('#kyuPrevClose').onclick=function(){ p.hidden=true; };
    p.querySelectorAll('input[data-k]').forEach(function(x){ x.onchange=function(){ try{ localStorage.setItem(x.dataset.k, x.checked?'1':'0'); }catch(e){} location.reload(); }; });
    p.querySelector('#kyuPrevCoin').onclick=function(){ if(!P){ alert0('製品モードのときだけ使えます'); return; } try{ var k='kp:ichinyan-bowl-wallet', w=JSON.parse(localStorage.getItem(k)||'{}'); w.coin=(w.coin|0)+50; w.earn=(w.earn|0)+50; localStorage.setItem(k, JSON.stringify(w)); }catch(e){} location.reload(); };
    p.querySelector('#kyuPrevReset').onclick=function(){ try{ var a=[]; for(var i=0;i<localStorage.length;i++){ var k=localStorage.key(i); if(k&&k.indexOf('kp:')===0) a.push(k); } a.forEach(function(k){ localStorage.removeItem(k); }); }catch(e){} location.reload(); };
    function alert0(t){ var n=document.createElement('p'); n.textContent=t; n.style.cssText='margin:8px 0 0;color:#ffe07a;font-weight:800'; p.appendChild(n); setTimeout(function(){ n.remove(); },2500); }
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', ui); else ui();
})();
</script>
""".replace('__CHEAP__', json.dumps(cheap))
m = re.search(r'<head[^>]*>', s)
assert m, 'head'
s = s[:m.end()] + '\n' + PRE + s[m.end():]
s = re.sub(r'<title>.*?</title>', '<title>キュッポケ 確認版</title>\n<meta name="claude:search" content="キュッポのころりんポケットの確認版。キャラクターの玉を引っぱって打ち、敵をたおしてカップに入れるパズルゴルフ。左はしの「確認版」から、コインでヒントを買うアプリの画面などを切りかえて見られる。">', s, count=1, flags=re.S)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(s, encoding='utf-8')
print('preview', OUT, len(s.encode('utf-8')))
