"""Materialize PR #16 inputs outside the plugin. See regression.md for the rubric."""

from pathlib import Path
from tempfile import mkdtemp

HERE = Path(__file__).resolve().parent


def prepare(root):
    def put(path, text):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def skill(folder, description, body):
        name = Path(folder).name
        put(f"{folder}/SKILL.md", f'---\nname: {name}\ndescription: "{description}"\n---\n\n{body}\n')

    # The one-character difference is in the YAML value, excluding quotes.
    normal = "受注をCSV形式に変換する。経理の取込準備で使う。"
    long = "受注データの明細をCSV形式に変換する。月次の取込処理に使う。" + "対象は国内取引と海外取引の明細および消費税額を含む帳票。" * 60
    for case, name, description in [
        ("A", "convert-orders", long[:1024]),
        ("B", "convert-orders", long[:1025]),
        ("C", "convert-orders", "<info>明細をCSV形式にする。</info> 受注の変換で使う。"),
        ("D", "claude-orders", normal),
        ("E", "convert-" + "x" * 57, normal),
        ("F", "convert-orders", normal),
    ]:
        skill(f"candidates/{case}/{name}", description, "取引番号と金額の順にCSVで返す。")

    skill("review/stock-total", "在庫ファイルの集計依頼で在庫数を合計する。",
          "負数があれば該当行を報告して終了し、それ以外は合計を返す。")
    skill("review/find-errors", "ログ調査時に最初に出たエラーを返す。", "")
    skill("review/make-card", "名刺を作る。" + "社名と部署を整形する。" * 95 + "名刺作成依頼で使う。",
          "受領した社名、部署、氏名を縦一列に並べた SVG を返す。")
    skill("review/map-orders", "受注マッピングを依頼された場合に取込用の行を作成する。",
          "[具体的な指示]\n変換前に[手順](references/format.md)を読む。")
    skill("review/route-doc", "申請書の変換依頼で、申請内容を印刷用の書式に変換する。",
          "変換前に[入力規則](references/entry.md)と[出力規則](references/print.md)を読み、申請内容を変換する。\n"
          "申請内容を変換するには `python3 scripts/convert.py input output` を実行する。")
    put("review/route-doc/references/entry.md", "申請者がいないときは中止。[出力規則](print.md)も参照する。\n")
    put("review/route-doc/references/print.md", "A4 に出力する。\n")
    put("review/route-doc/references/legacy.md", "B5 の手順。\n")

    put("evaluate/import-orders/SKILL.md", (HERE / "import-orders.md.in").read_text(encoding="utf-8"))
    put("evaluate/import-orders/references/batch.md", "500件ずつ分割する。出力列は伝票番号・金額の順にする。\n")
    put("evaluate/import-orders/iteration_log.json", '{"iteration":1,"theme":"伝票番号の先頭ゼロを失う失敗を防ぐための制約を追加"}')
    skill("evaluate/check-id", "商品IDの確認を依頼された場合、桁数と文字種を検証する。",
          "8 桁の半角数字なら「有効」、それ以外は「無効」を返す。")

    put("edit/export-sales/SKILL.md", (HERE / "export-sales.md.in").read_text(encoding="utf-8"))
    put("edit/export-sales/assets/cover.html", "<header>売上</header>\n")
    skill("edit/keep-flat", "監査ログの保存依頼で記録を保存する。",
          "監査ログを保存する。失敗時は一度だけ再試行する。\n"
          "記録の前に時刻を UTC に変換する。時刻は記録前に UTC に揃える。\n"
          "## 障害対応\n保存に失敗した場合は再試行してはならない。")
    skill("edit/advice", "欠席連絡を要約する。", "欠席連絡を要約する。氏名と日付だけを出力。氏名と日付だけを出力。")


if __name__ == "__main__":
    directory = Path(mkdtemp(prefix="skill-creator-"))
    prepare(directory)
    print(directory)
