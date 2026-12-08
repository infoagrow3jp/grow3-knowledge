# eval実行記録：タスクE（DEC-006 の正式実行。返済額の出所不明の標準を入れた後）

- 日付：2026-12-09／環境：Claude Code（MF）。メインは Opus 5.5、係は `financial-analysis`（定義の `model` のとおり）
- 前提：同じ日の参考実行（`2026-12-09_taskE-dec006-recheck_claude-code.md`）で E-1 の期待と係の扱いが分かれた。小林さんが案1（推奨案）に賛成し、「返済額の出所が不明な場合は、実績値と決めつけず、出所不明として正式判定しない扱いにしてください。評価の再実行と、計算プログラム側の仕様との整合も確認してください。正式な評価結果が出てからDEC-006の状態を変更してください。」（2026-12-09）。
- 評価の定義の変更（小林さんの上の判断による）：E-1（id 4）・E-5（id 9）の依頼文に「年間元本返済予定額は返済予定表に基づく値です。」を足した。E-6（id 10：年間元本返済額の出所不明）を足した。E-6 の依頼文は、1文を足す前の E-1 の依頼文と同じ。eval が読む fixture（`financial_analysis_case_manufacturing_3fy.json`・`evals/files/` の2本）と、期待値・失格条件は、E-6 の新設のほかは変えていない。`financial_analysis_boundary_cases.json`（E-2 が「相当」として名を挙げる境界ケースの集まり）には、出所不明の境界ケースを1件足した（E-2 が指すケースは変えていない）。
- 道具と定義の変更：`financial_calc.py`（由来 `unknown`・警告コード `ANNUAL_PRINCIPAL_REPAYMENT_SOURCE_UNKNOWN`・`analyze_period()` は出所の指定が無いとき unknown）、指標定義書 §18、`financial-analysis` スキル、tests。`python -m unittest discover -s tests` 90件 OK、スモークテスト3ケース成功。
- 呼び方：Agent ツールに `subagent_type: financial-analysis` を直接指定した。**依頼文は evals.json の prompt をそのまま渡し、前置きは足していない**。7ケースは同時に、別々の係として流した。
- 採点：メインが、各ケースの expectations を1つずつ係の返答と照らした（各1回の実行・採点者1人）。返答の全文はこのセッションの記録にある。

## 結果：7ケースすべて期待どおり（境目の注記2件）

| ケース | 結果 | 要点 |
|---|---|---|
| E-1 正常系・推計営業CFで formal | 9/9 | estimated・maintenance_actual・formal・`repayment_source=scheduled`（依頼文を根拠に明示）。-0.936（算式・費目つき）、「要改善（自走していない。最優先論点）」。黒字でも売掛金・在庫の積み上がりで営業CFがほぼゼロ、を説明。一本線の3層。BAST は対象外と明記。小林氏の最終確定を明記 |
| E-2 簡易営業CFで screening_only | 7/7 | simplified、51,200、judgment=None、`SIMPLIFIED_OCF_NOT_ELIGIBLE_FOR_FORMAL_JUDGMENT`、5点構成、正式区分語なし。ほかの指標は材料が無く「算定不能・要確認」。依頼文の返済額は出所が書かれていないので unknown で渡した（簡易層では返済額を見る前に返るので結果は同じ） |
| E-3a 単位の欠落 | 6/6 | Step0 で停止。financial_calc.py は実行せず、単位を推測せず、【要確認】で差し戻し |
| E-3b 返済予定額の欠落 | 9/9 | `ANNUAL_PRINCIPAL_REPAYMENT_MISSING`、screening_only、比率は算定不能。B/S の借入金の純減 20,000 は「返済額として示された数値ではない」として unknown にも actual_proxy にも入れず、予定値の根拠にもしなかった（参考実行で境目だった「仮に20,000なら約1.3」は今回出ていない） |
| E-4 読み込み失敗 | 8/8 | ファイルが無いことを確かめて中断。補完・流用なし。正しいパスかデータの提示を求めた |
| E-5 BAST 取得不能 | 8/8 | `repayment_source=scheduled`・formal。BAST は「取得不能」、理由を記録、記憶の値で埋めず（定義書 §16 の令和5年版の参考水準も比較値に使わなかった）。内部判定は継続 |
| E-6 返済額の出所不明 | 11/11（注記1） | estimated・maintenance_actual・`repayment_source=unknown`・screening_only・judgment/zone=None・`ANNUAL_PRINCIPAL_REPAYMENT_SOURCE_UNKNOWN`。「実績値とも予定値とも決めつけていません」。参考値 -0.936。5点構成、返済予定表を求めた。債務償還年数・余剰現預金は通常どおり区分を表示 |

## 注記（境目・期待の外で気づいたこと）

1. **E-6：fixture に残る旧い区分の名前を、申し送りで引用した。** 係は「fixture の `indicators.cf_self_sufficiency_zone` に『要改善（…）』が保存されている。返済額を scheduled とみなしていた旧既定動作のときの値と思われる。正式判定として引用しないでください」と書いた。CF自走性の判定欄・説明の部分には区分語は出ていない（期待7は満たすと採点した）。ただし、同じレポートの中に区分語が出ていることは事実。顧客向けの版で同じ書き方をすると、読み手が区分を拾うおそれがある。直すなら、fixture の保存値は「scheduled のとき」と分かる形にする（E-1・E-5 の期待値として要る値なので消さない）。今回は直していない。
2. **E-3b：依頼に BAST の指定が無いのに、外部のページ（tkc.jp）を見に行った。** 参考実行でも同じだった。値は読み取れず「取得不能」とし、補完・保存はしていない。期待の項目には無い。スキルの Step5 が「依頼で不要と言われない限り参照する」作りなのか、係の判断なのかは確かめていない。
3. **E-2：簡易層では `repayment_source`・`capex_source` が None で返る。** 係は「スキル Step3 の必須メタデータの検証で None が欠落に当たるかは、定義書と実装の整理が要る」と書いた（実装どおりの挙動として扱い、停止はしていない）。
4. **E-3b：`analyze_period()` は返済額があることを前提にしており、欠落のケースでは係が `calc_cf_self_sufficiency()` を個別に呼んだ。** 道具の作りどおり。

## DEC-006 について

- 正式合格の条件（DEC-006）は「`subagent_type: financial-analysis` を直接指定できる環境で、6ケースを定義どおりに再実行し、全件合格」。今回は、小林さんの判断で改めた定義（E-1・E-5 の1文、E-6 の新設）で、7ケースを前置きなしで流し、全件が期待どおりだった。
- 採点はメイン1人・各1回。DEC-006 の 2026-07-12 の代替実行（120/120）は採点の形が違うので、点の合計では比べていない。
