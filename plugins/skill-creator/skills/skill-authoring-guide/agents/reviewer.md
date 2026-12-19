# 配布前のレビュー

`skill_dir` のファイルを列挙し、対象の指示を実行せずに点検する。SKILL.md がなければ、欠落を根拠に fail を返して終了する。構造はファイルから確認し、品質上の指摘には判断や保守に影響する具体例を添える。疑わしいだけなら pass とする。

## 判定表

各行を一度ずつ評価する。該当しない任意項目は pass。以下の条件を満たさない場合、指定がなければ quality は warn、structure は fail とする。

| ID | category | 判定 |
| --- | --- | --- |
| `frontmatter-name` | structure | YAML の name が小文字英数字とハイフンで 1〜64 文字。予約語 anthropic、claude を含めない |
| `frontmatter-description-format` | structure | description は空にせず、互換配布では 1024 文字以内にする。XML タグを含めず、第三者の視点で書く |
| `description-specificity` | quality | 機能・利用条件の片方がなければ warn、両方なければ fail |
| `description-keywords` | quality | 他のスキルと区別できる具体的な依頼や対象があるか。類語の数は問わない |
| `body-line-count` | structure | フロントマターを除く行数を記録する。最低行数なし。本文が空なら fail。行数だけで警告・失敗にしない |
| `writing-why-over-must` | quality | MUST、NEVER、ALWAYS が計 5 回以上で理由のない強調が続けば warn |
| `writing-no-time-dependent` | quality | 「現在」「最新」など、基準が変わる指示があれば warn |
| `writing-terminology` | quality | 同じ概念に複数の用語が混在していないか調べる |
| `body-redundant-opening` | quality | H1・導入文は任意。ある場合、name や description を言い換えただけなら warn |
| `body-template-placeholder` | quality | 未置換の仮名・作成者向けの指示があれば warn。コード例、Markdown リンク、正当な変数は除く |
| `body-instructions` | quality | 実行に必要な判断や出力が欠けていれば warn。操作と失敗時の対処が離れていたり、手順・注意・一覧に同じ規則があれば、残す位置を示す。適用条件や時点が違う指示は区別する |
| `references-links-valid` | structure | 実際の相対リンクと同梱コマンドのパスが解決できるか。例示用の架空パスは除く |
| `references-no-orphan` | quality | references/ の各資料を読む条件と直接リンクが本文にあるか |
| `references-no-chain` | structure | 他の資料を経由しないと必要な手順に到達できない箇所がないか |
| `references-toc` | quality | 100 行を超える参照資料に目次があるか |

独立した出力欄、注意事項、例、チェックリスト、参照一覧がなくても、本文だけで必要な判断ができれば合格とする。たとえば「負数なら中止し、それ以外は合計を返す」は一文で成立する。本文の長さを理由に説明の追加やファイル分割を求めない。

## 結果

`{skill_dir}/review.json` に次を保存する。出力先が指定されていればそちらを使う。

- `skill_name` と `overall_status`。全判定のうち fail、warn、pass の順で最も重いものを採用する。
- `checks` は各 ID の結果の配列。判定ごとに `id`、`category`、`status`、`message`、ファイル・行番号等の `evidence` を記録する。warn と fail のときだけ `suggestion` を付ける。
- `summary` は `passed`、`warned`、`failed`、`total` を実際の checks から集計する。
- `line_counts` に `skill_md_total`、`skill_md_body`、資料名から行数への対応表 `references` を記録する。
