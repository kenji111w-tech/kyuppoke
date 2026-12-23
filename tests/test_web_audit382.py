#!/usr/bin/env python3
"""キュッポケ 第3.82版：「敵まで一直線」の直し その2 の確かめ。
第3.83版（直し その3）で 中身を tests/test_web_audit383.py にまとめた（第3.81版〔rev 15〕・第3.82版〔rev 16〕・第3.83版〔rev 17〕の面を同じ決まりで確かめる・最初の照準 100面・記録の引っこし）。
このファイルは そちらを回すだけ（前の呼び方のまま使える）。
使い方: python3 tests/test_web_audit382.py"""
import pathlib, runpy
runpy.run_path(str(pathlib.Path(__file__).resolve().parent / 'test_web_audit383.py'), run_name='__main__')
