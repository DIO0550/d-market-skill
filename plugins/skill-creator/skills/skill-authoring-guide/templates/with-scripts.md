---
name: convert-orders
description: "受注 CSV を検証して取込用 JSON に変換する。受注データの一括取込を準備するときに使う。"
---

スキルのルートで実行する。入出力には絶対パスを使う。

1. `python3 scripts/validate.py "$input"` が失敗したら、不正な行と理由を報告して終了する。
2. `python3 scripts/convert.py "$input" "$output"` で変換する。成功時は出力先を返し、失敗時はエラーを報告する。
