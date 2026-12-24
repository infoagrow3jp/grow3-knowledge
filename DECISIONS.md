# Grow3 Knowledge OS 設計判断ログ

このファイルは、Grow3 Knowledge OSの構成・境界・運用に関する重要な設計判断と、その理由を記録する。
理論の定義、実務手順、各OS本文の内容はここに再掲しない。

## 記録形式

### DEC-XXX｜判断タイトル
- 日付：
- 状態：確定／保留／廃止
- 対象：
- 決定：
- 理由：
- 採用しなかった案：
- 見直し条件：

## 判断ログ

### DEC-001｜Knowledgeと設計判断を分離する
- 日付：2026-07-10
- 状態：確定
- 対象：リポジトリ全体構成
- 決定：汎用知識（理論・運用ルール）本体と、その構成に関する設計判断を別に管理する。設計判断はDECISIONS.mdに記録し、既存7ファイルの本文には含めない。
- 理由：知識本体と「なぜその構成にしたか」という経緯が同じファイルに混在すると、実務参照時に不要な文脈を読む負荷が生じ、複数AIが手順と方針を混同する原因になるため。
- 採用しなかった案：各*-os.mdファイルの末尾に改訂履歴・設計判断欄を持たせる案。
- 見直し条件：DECISIONS.mdの運用実績が積み重なり、対象ファイルごとの参照性を高める必要が生じた場合。

### DEC-002｜新ルールは実務上の不足を確認してから最小限追加する
- 日付：2026-07-10
- 状態：確定
- 対象：ルール追記の運用方針
- 決定：AI向けルールやテンプレートを事前に大量整備せず、実務で使用した結果、既存ファイルに不足が確認された場合のみ最小限追記する。
- 理由：一度の成功例をすぐ共通ルールに昇格させると、個別事情に基づく判断が誤って一般化されるリスクがあるため。
- 採用しなかった案：CLAUDE.md、AGENTS.md、.cursor/rules等を先行して整備する案。
- 見直し条件：複数案件で同一の不足が繰り返し確認され、その都度追記するコストが無視できなくなった場合。

### DEC-003｜研修時間の検算ルールはgrow3-training-design-os.mdに置く
- 日付：2026-07-10
- 状態：確定
- 対象：時間設計パターン（grow3-training-design-os.md 第3部）
- 決定：研修時間の検算ルールは、DECISIONSではなく、実行時に参照するgrow3-training-design-os.mdに記載する。
- 理由：検算は研修設計のたびに確認すべき運用ルールであり、設計判断ログに置くと実務上の参照動線から外れるため。
- 採用しなかった案：検算手順をDECISIONS.mdに記載する案。
- 見直し条件：同じ検算ルールが複数の設計OSで共通利用され、横断ルールとして切り出す必要が生じた場合。

### DEC-004｜確定した区分名称・判定文言は言い換えず原文のまま採用する
- 日付：2026-07-12
- 状態：確定
- 対象：financial-analysis 指標定義書（CF自走性の安全余裕度区分。閾値表を伴う基準書全般に準用）
- 決定：ユーザーが確定した閾値の区分名称・判定文言は、一般的なレーティング表現（例：危険／標準／良好／優良）に言い換えず、確定した原文の名称をそのまま採用する。名称が伝える診断トーンの強さは、数値閾値と同じく確定判断の一部として扱う。参考として、本件で確定したCF自走性の区分名称4つを確定値として記録する：**要改善（1.0未満）／ぎりぎり（1.0以上1.2未満）／標準（1.2以上1.5未満）／余裕（1.5以上）**。
- 理由：2026-07-12、CF自走性の安全余裕度閾値をv0.2指標定義書に統合した際、Cursor側が確定名称を「危険／標準／良好／優良」という一般的なレーティング語に善意で置き換えた。結果、1.0〜1.2帯（自走はしているがショック耐性がない帯）が「標準」と表示され、確定内容（「ぎりぎり」＝警告帯）より一段甘い診断トーンになる誤りが発生した。これは第0原則（依頼範囲外を善意で変更しない）が防ごうとしている典型パターンであり、名称・文言は「表現の自由度が高い部分」ではなく確定事項として扱う必要がある。
- 採用しなかった案：区分名称は表現上の裁量とみなし、AIが文脈に応じて自然な言い回しに整えることを許容する案。
- 見直し条件：同様の名称置き換えが再発した場合、standards-authoringスキル等の共通ルールに明文化して昇格させる。

### DEC-005｜financial-analysisを独立した5体目のサブエージェントとして新設し、正本参照原則を適用する
- 日付：2026-07-12
- 状態：確定
- 対象：`.claude/agents/financial-analysis.md`、`.claude/skills/financial-analysis/SKILL.md`、`docs/financial-analysis_指標定義書_v0.2.md`、`financial_calc.py`
- 決定：
  - 決算書の持続可能性分析を、既存4体と同一のfrontmatter規約に従う、独立した5体目のカスタムサブエージェント`financial-analysis`として新設する。
  - 指標の算式・閾値・区分名称の唯一の正本は指標定義書v0.2とし、`financial_calc.py`をその実行形とする。SKILL.mdおよびサブエージェント定義には、算式・閾値・区分名称を複製しない。
  - 営業CFは、実績営業CF、推計営業CF、簡易営業CFの優先順位で解決する。簡易営業CFはスクリーニング専用とし、正式判定には使用しない。
  - レポートは、第1層フロー（CF自走性）、第2層ストック（債務償還年数）、第3層バッファ（余剰現預金）の順で構成する。
  - `judgment_status=screening_only`の場合、CF自走性の正式な判定区分を表示しない。参考計算値、スクリーニング値である旨、正式判定を行っていない理由、警告コード、追加必要資料のみを表示する。
  - BASTベンチマークはリポジトリへ保存せず、実行の都度Webで速報版を参照する。取得不能時は、記憶、過去値、他年度値で補完しない。BASTは内部判定を上書きしない。
  - `financial_calc.py`の実行失敗または必須メタデータ欠落を検知した場合、手計算、推測、独自ロジックで補完せず、分析を中断する。
  - 本サブエージェントの出力は下書きであり、顧問先送付版の最終確定は小林裕司が行う。
- 採用しなかった案：算式・閾値をスキルまたはサブエージェント定義へ複製する案。改訂時に正本とのズレが生じるため不採用とした。
- 補足：運用上の正式登録およびeval合格状況はDEC-006を参照する。

### DEC-006｜financial-analysis Eタスクの正式合格を、Taskツールへの登録確認まで保留する
- 日付：2026-07-12
- 状態：保留 → 2026-12-09 正式合格（小林さんの判断で改めた定義による。採点は Claude Code の1人・各1回。下の「2026-12-09 追記」）
- 対象：`.claude/skills/grow3-judgment/evals/evals.json`のfinancial-analysis Eタスク
- 決定：
  - `generalPurpose`による代替実行では、E-1、E-2、E-3a、E-3b、E-4、E-5の6ケースについて、6/6 PASS、120/120、修正後の致命的不合格0件を確認済みである。
  - ただし、代替実行の結果は正式合格として扱わない。
  - 正式合格は、Taskツールで`subagent_type: financial-analysis`を直接指定できる環境において、既存のeval定義、fixture、期待値および失格条件を変更せずに6ケースを再実行し、全件合格した時点で確定する。
- 理由：
  - 複数の新規トップレベルチャットで、Taskツールへ`financial-analysis`を直接指定したが、`Invalid enum value`で拒否された。
  - ファイル配置、ファイル名、frontmatter、YAML構文、改行コード、リポジトリ同期状態を確認したが、登録済みの既存4体との差異や客観的な不備は確認できなかった。
  - このため、原因はTaskツール側の登録・キャッシュ機構またはCursor環境側にあると判断し、定義ファイルへの推測的な変更は行わない。
  - Cursorアプリの完全終了・再起動後、新規トップレベルAgentチャットで再確認したが、`financial-analysis`はTaskツールの`subagent_type`一覧へ登録されなかった。
  - `Invalid enum value`で拒否され、許可一覧には既存4体のみが表示された。
  - ファイル側に新たな不備は確認されなかったため、定義ファイルの追加修正は行わない。
  - 参考評価6/6 PASS・120/120・修正後の致命的不合格0件は維持するが、正式登録経由ではないため正式合格とはしない。
- 採用しなかった案：`generalPurpose`による代替実行の120/120を正式合格として確定する案。
- 見直し条件：
  - CursorまたはTaskツールの仕様更新により、リポジトリ内の新規カスタムサブエージェントが`subagent_type`へ登録可能になった場合。
  - 既存4体の登録方法や設定場所に、新たな客観的情報が判明した場合。
  - 上記いずれかの時点で正式登録を再確認し、登録された場合のみ既存Eタスク6ケースを正式実行する。
- 2026-12-09 追記（正式合格）：
  - 見直し条件の1つ目に当たった（Claude Code では `subagent_type: financial-analysis` を直接指定できる）。参考実行で E-1 の期待と係の扱いが分かれたため、小林さんが案1の方向に賛成し、ただし実績の代用値（actual_proxy）とみなす形ではなく、出所不明（unknown）に改めた（DEC-053）。その判断で E-1・E-5 の依頼文に1文を足し、E-6 を足した。上の「既存のeval定義…を変更せずに」は、この改めた定義で流したと読み替える。
  - 改めた定義で7ケースを前置きなしで流し、全件が期待どおりだった。E-6 は道具を直したあとに作った期待で、採点は道具を直した Claude Code 自身が行った。記録：`evals/runs/2026-12-09_taskE-dec006-recheck_claude-code.md`（参考実行）、`evals/runs/2026-12-09_taskE-formal_claude-code.md`（正式実行）。
  - 未解決（次に実案件で使うときに見る）：E-6 の申し送りで、fixture に残る旧い区分名（「要改善…」）を引用した。過去の保存値がある実案件でも起こりうる。E-3b で、依頼に無い BAST の外部参照をした。

### DEC-007｜ある薬局への初回適用で判明した入力由来管理をfinancial-analysis標準仕様へ還流する
- 日付：2026-07-12
- 状態：確定
- 対象：`docs/financial-analysis_指標定義書_v0.2.md` §18、`financial_calc.py`（`calc_cf_self_sufficiency`・`resolve_annual_principal_repayment`・`resolve_maintenance_investment`）、`.claude/skills/financial-analysis/SKILL.md`、`tests/`配下のfixture・回帰テスト
- 決定：
  - 年間元本返済予定額は、返済予定表に基づく正式値（`scheduled`）・当期実績返済額の代用値（`actual_proxy`）・手動見積額（`manual_estimate`）・欠落（`missing`）を入力項目として分離する。formal判定は`scheduled`が入力された場合に限り、それ以外は`judgment_status=screening_only`とし、由来ごとに警告コードを分ける（`actual_proxy`と`missing`は別警告）。
  - 維持投資の実額は、維持・更新投資として確認済みの場合のみ`capex_source=maintenance_actual`とする。旧称`actual`は廃止する。成長投資混在の疑いがある総capexは`total_capex_proxy`として保守参考シナリオ専用とし、基本計算・正式判定（`judgment`・`judgment_status`）を上書きしない。
  - CF自走性の正式判定は、営業CFが`actual`または`estimated`であり、かつ返済額が`scheduled`である場合に限る。`simplified`営業CFは正式判定に使用しない（既存ルールを維持）。
  - 顧客データ・実数・BAST参照実数・Dropboxパス・分析ドラフトはgrow3-knowledgeへ保存しない。回帰テスト・fixture・eval素材は架空データのみとする。
- 理由：
  - ある薬局への初回適用で、返済予定表未提供の実績返済額を分母に代入したまま`judgment_status=formal`相当の表示に近づく誤り、および固定資産増減実額を「維持投資確認済み」とみなしすぎるリスクが顕在化した。入力の由来と判定可否をAPI・定義書・テストで機械的に分離しないと、初回スクリーニング段階で正式判定に見える出力が生成される。
  - 本判断はorganization-diagnosis設計の参照元となるfinancial-analysis基盤の確定条件であり、個別案件の分析結論そのものではない。
- 採用しなかった案：
  - 返済額・capexの由来をレポート文言のみで区別し、`financial_calc.py`の入出力契約は変更しない案（後工程・別コンテキストで再発するため不採用）。
  - `actual_proxy`でも参考値が算出できれば、警告なしでゾーン名を表示する案（正式判定の定義と矛盾するため不採用）。
- 見直し条件：
  - 返済予定表・固定資産台帳等の入力契約をorganization-diagnosis側へ拡張する際、本仕様と矛盾する要求が生じた場合。
  - 同種の由来混同が別指標で再発した場合、standards-authoring経由で横断ルールへ昇格させる。

### DEC-008｜organization-diagnosis設計メモv0.1を確定し、「解釈の由来管理」を組織診断基盤の中核原則として採用する
- 日付：2026-07-12
- 状態：確定
- 対象：`docs/organization-diagnosis_設計メモ_v0.1.md`（将来のOS、schema、validator、skillの設計基準）
- 決定：
  - organization-diagnosis設計メモv0.1を、将来のOS、schema、validator、skillの設計基準として確定する（status: frozen）。
  - 中核構造として次を採用する：Evidence ledger、Pattern register、Hypothesis register、Causal edge / loop register、verification_action、validator。
  - **中核原則**
    - 事実、反復Pattern、構造仮説、メンタルモデル仮説を分離する。
    - 語られていない因果やメンタルモデルを創作しない。
    - validatorは形式的追跡可能性を保証するが、真実性は保証しない。
    - 出典照合を財務分析における検算の対応物とする。
    - MEASUREDは証拠であり、意味づけは仮説とする。
    - フレームワークは仮説生成の必須チェックリストではなく照合レンズとする。
    - 顧客提示版と最終判断は小林裕司が確定する。
    - 実顧客情報をPublicリポジトリへ保存しない。
  - **安全規律**
    - 話者帰属と質問文脈を管理する。
    - rejected Evidenceを支持・反証・棄却根拠に使用しない。
    - restricted_hrの秘匿性を派生物へ継承する。
    - exclude_from_org_diagnosisを順序外の強制除外値とする。
    - 個別労務、法務、健康情報等を一般の組織診断へ吸収しない。
  - **仮説管理**
    - CONFIRMEDは使用しない。
    - SUPPORTED／WEAKENED等の慎重な状態語彙を使用する。
    - REVISEDは状態ではなく改訂操作とする。
    - 棄却・改訂された仮説も履歴として残す。
    - SUPPORTEDの主要根拠には確認済みEvidenceを要求する。
  - **未確定事項**
    - 保存形式、Dropbox配置、各registerのstatus、measured_trend、verification_actionのregister化、occurrence_keyの粒度等の16項目は、善意に確定せずschema段階へ送る。
  - **今後の扱い**
    - schema段階で新しく判明した論点は、設計メモの失敗として無限に遡及修正せず、schema設計から得られた新しい発見として管理する。
- 理由：
  - financial-analysis（DEC-005〜007）では、数値の由来と判定可能範囲を管理する設計を確立した。組織診断では決定論的な計算核を置けないため、同じ考え方を「解釈の由来管理」へ展開する必要があった。
  - 組織診断の品質中心を「もっともらしい構造の提示」ではなく、Evidence・Pattern・Hypothesis・因果edgeの追跡可能性と、未確認事項の明示に置くことで、裕司さんの見立てへ安全に新しい視点を加える基盤とする。
- 採用しなかった案：
  - 決定論的計算核（organization_calc.py相当）を置き、仮説の真実性を機械保証する案。
  - SSR・7S等のフレームワークを仮説生成の必須チェックリストとして全案件に強制適用する案。
  - §23の未確定16項目を設計メモ段階で善意に確定する案。
- 見直し条件：
  - schema設計段階で設計メモと矛盾する論点が判明した場合（設計メモの無限遡及修正は行わず、schema設計の発見として管理する）。
  - 初弾実案件検証（設計メモ§22）で、設計メモv0.1の運用限界が確認された場合。

### DEC-009｜organization-diagnosis schema設計メモv0.1を確定し、「解釈の由来管理」を実装可能なregister構造として採用する
- 日付：2026-07-12
- 状態：確定
- 対象：`docs/organization-diagnosis_schema設計メモ_v0.1.md`（JSON Schema・validator・fixture実装の設計基準）
- 決定：
  - `docs/organization-diagnosis_schema設計メモ_v0.1.md` をv0.1として凍結する（status: frozen）。
  - organization-diagnosisでは、Evidence、Pattern、Hypothesis、Causal Structure、Verification Action等を分離したregister構造を採用する。
  - 顧客master register、MTG input snapshot、manifest索引によって、解釈と入力データの追跡可能性を確保する。
  - JSON SchemaはDraft 2020-12を使用し、9ファイルへ分割する。
  - registerはJSONを正本とし、内部診断ブリーフはMarkdown生成物とする。
  - `mtg_session_id` をinput snapshotの識別子として使用する。
  - Evidenceの出典ファイルは、相対パス、SHA-256、取得日時、ファイルサイズによって追跡する。
  - derived_summaryは元Evidenceへ遡れる場合のみ認める。
  - validatorは形式的な追跡可能性と横断整合性を検査するが、Evidenceの真実性やHypothesisの正しさまでは保証しない。
  - schema実装中に発見された新論点は、凍結済み設計メモの失敗として遡及修正せず、実装段階の新しい発見として管理する。
- 理由：
  - 凍結済みのorganization-diagnosis設計メモ（DEC-008）で定めた「解釈の由来管理」を、実データとして保存・検証できる構造へ落とす必要がある。
  - Evidenceと解釈を分離し、どの入力から、どの判断を経て、どの仮説や因果構造が生成されたかを追跡できるようにするため。
  - schemaとvalidatorの責務を分け、形式的整合性と内容上の妥当性を混同しないため。
- 採用しなかった案：
  - registerをMarkdown/YAMLで保持し、schema検証を後回しにする案。
  - 単一巨大JSON Schemaですべてのregisterを定義する案。
  - input snapshotを相対パスのみで保持し、内容ハッシュを記録しない案。
- 見直し条件：
  - schema JSON実装段階で、凍結済みschema設計メモと矛盾する論点が判明した場合（設計メモの無限遡及修正は行わず、実装段階の発見として管理する）。
  - validator初弾実装後、register envelopeまたはMTG snapshotの運用限界が確認された場合。

### DEC-010｜organization-diagnosis schemaの$id名前空間に管理可能なgrow3.jpドメインを採用する
- 日付：2026-07-12
- 状態：確定
- 対象：`schemas/organization-diagnosis/common.schema.json` および将来の organization-diagnosis schema群（9ファイル分割）
- 決定：
  - organization-diagnosis schema群の `$id` 基底URIを次とする：`https://grow3.jp/schemas/organization-diagnosis/v0.1/`
  - `common.schema.json` の `$id` は次とする：`https://grow3.jp/schemas/organization-diagnosis/v0.1/common.schema.json`
  - schema間の参照には、原則として同一ディレクトリを基準とする相対 `$ref` を使用する（例：`common.schema.json#/$defs/registerEnvelope`）。
  - 凍結済みschema設計メモ§5-3の `grow3.dev` 例示は、名前空間が未指定だった修正過程で追加され、管理根拠の確認されていない値だった。
  - `grow3.dev` を株式会社グロウスリーが管理する根拠は確認できないため、schema識別子には採用しない。
  - 管理下にある公式ドメイン `grow3.jp` を、リポジトリ名やブランチ構成に依存しない安定した名前空間として採用する。
  - 凍結済み設計メモは遡及修正せず、schema実装段階で判明した新しい横断的判断として本DECISIONに記録する。
  - common schemaを開いた抽象基底とし、各具体register schemaのルートで `unevaluatedProperties: false` を使用する合成方式が、Draft 2020-12 validator（jsonschema）による実行検証で成立した。
- 理由：
  - `$id` はschema識別子および相対 `$ref` 解決の基点となるため、管理主体が明確な安定した名前空間が必要。
  - 管理根拠のない、もっともらしいドメインを推測で採用しないため。
  - 凍結文書内の例示であっても、出典や管理根拠のない値を実装上の正本へ昇格させないため。
  - schema実装で発見した新論点を、凍結文書の遡及変更ではなくDECISIONとして管理するため。
- 採用しなかった案：
  - 凍結済みschema設計メモ§5-3の `grow3.dev` 例示を、そのまま実装上の正本URIとして採用する案（管理根拠が確認できないため不採用）。
  - `$id` をリポジトリ相対パスまたは `file://` URI のみとし、HTTP名前空間を使わない案（相対 `$ref` の解決基点として `$id` URI を使う現行方針と整合しないため不採用）。
- 見直し条件：
  - organization-diagnosis schema群の公開配布方針が変わり、別の公式名前空間へ移行する必要が生じた場合。
  - 相対 `$ref` 解決が、採用validatorまたは配布環境で再現不能と判明した場合。

### DEC-011｜organization-diagnosis Manifestを非正本の再構築可能索引として固定する
- 日付：2026-07-13
- 状態：確定
- 対象：`organization_diagnosis_manifest.schema.json`、将来のManifest validator／builder、mtg_input_snapshot／brief_metadataとの責務境界
- 決定：

  **既存凍結仕様（schema設計メモv0.1・DEC-008/009より。今回新規発明ではない）：**
  - Manifestは顧客単位の索引であり、内容の正本ではない。
  - Manifestなしでもregister単体のschema検査が可能である。
  - トップレベル管理項目は `schema_version` / `case_id` / `registers` / `mtg_sessions` / `briefs` / `created_at` の6項目である。
  - `registers` は各registerファイルパスと `last_updated_at`（RFC3339）を持つ。
  - `briefs` はブリーフファイルパスと `generated_at` を持つ。
  - `created_at` はManifest初回作成日時である。
  - `mtg_session_id` はinput snapshotの識別子を兼ねる。snapshotファイル名は `inputs/MTG-YYYYMMDD-NNN.json` である。
  - Manifestはcommonの `registerEnvelope` を使用しない。
  - `last_seq` はv0.1 Manifestの正式管理項目リストに含まれない（§8-2の連番方式比較表の「manifestまたはregister内」は実装コスト候補の併記であり、Manifest採用を意味しない）。
  - `register_snapshot_hash` と `generated_from_registers_at` はbrief frontmatter側の項目である。

  **今回の合成判断（凍結規則の組み合わせ）：**
  - register JSON本体、mtg_input_snapshot JSON本体、brief frontmatterが各情報の正本である。
  - Manifestに記録する `relative_path` / `last_updated_at` / `mtg_session_id` / `generated_at` は発見性・一覧性のための非正本キャッシュである。矛盾時は常に本体を正とし、Manifest値で本体を上書きしない。
  - Manifestの索引内容（registers／mtg_sessions／briefsの構成）は本体ファイルとディレクトリ構成から再構築可能とする。byte-for-byte完全一致の再生成は要求しない。
  - `mtg_sessions` はMTG session ID文字列の配列とする。snapshot path・session_date・input_files等はsnapshot本体に存在するためManifestへ重複保持しない。
  - register entryの `last_updated_at` およびbrief entryの `generated_at` は本体値のキャッシュである。

  **今回の新規判断（凍結文書に具体構造がなく人間判断で確定）：**
  - `created_at` のみManifest固有の運用メタデータとする。再構築時は既存の有効な `created_at` を保持する。ファイル喪失時のみ新しい `created_at` を記録する。
  - v0.1ではManifestの手動作成・手動修復を許可する。将来の専用builderが索引内容の再構築を担当する。validatorは不一致を検出・報告するのみで、Manifestや本体を自動変更しない。
  - `registers` は固定5キーobject（`evidence` / `patterns` / `hypotheses` / `causal` / `verification_actions`）とし、5キーすべてをrequiredとする。
  - 各register entryは `relative_path` と `last_updated_at` をrequiredとし、パスフィールド名を `relative_path` とする。
  - 各registerの `relative_path` は `_org_diagnosis/` 基準の固定値とする（`registers/evidence.json` 等）。
  - `briefs` は `relative_path` と `generated_at` の最小object配列とする。brief pathは `^briefs/[^/\\]+\.md$` パターンとする。
  - `mtg_sessions` と `briefs` は空配列を許可する（`minItems` は設けない）。
  - rootの `extensions` のみ許可し、register／mtg／brief entry単位のextensionsは許可しない。
  - Manifestトップに `last_updated_at` / `updated_at` / 再生成日時を追加しない。
  - キャッシュ日時不一致・未索引ファイルは原則WARN候補。参照先ファイル不存在・case／ID不一致はManifest整合性ERROR候補とする。

- 理由：
  - 二重管理された真実を作らないため。
  - Manifest破損が診断データ本体の喪失にならないようにするため。
  - snapshot／brief metadataとの責務重複を避けるため。
  - fixed structureにより重複registerや表記ゆれをschemaで防ぐため。
  - 将来のManifest builder実装を可能にするため。
- 採用しなかった案：
  - Manifestを独立した内容正本とする。
  - registersを自由配列にする。
  - MTG snapshot pathやsession_dateをManifestへ複製する。
  - brief entryへMTG関連情報やregister hashを追加する。
  - ManifestへID採番用 `last_seq` を置く。
  - entryごとにextensionsを許可する。
- 見直し条件：
  - register種類が5種類から変更される。
  - データファイル配置規則が変更される。
  - Manifest builderの実装で固定パス運用が困難と判明する。
  - 複数brief階層が必要になる。
  - Manifestを外部システムとの同期正本として使用する必要が生じる。

### DEC-012｜organization-diagnosis brief metadataをfrontmatter生成情報に限定する
- 日付：2026-07-13
- 状態：確定
- 対象：`brief_metadata.schema.json`、将来のbrief generator／validator／frontmatter extractor／YAML parser、Manifestとの責務境界
- 決定：

  **既存凍結仕様（schema設計メモv0.1・DEC-011より。今回新規発明ではない）：**
  - 内部診断ブリーフはMarkdown生成物であり、register JSONが診断内容の正本である。
  - brief_metadataはMarkdown本文ではなくfrontmatter用schemaである。
  - frontmatterに `generated_from_registers_at` を付与する。
  - frontmatterに `register_snapshot_hash` を置く構想がある。
  - `register_snapshot_hash` の算法はbrief_generator実装時に確定する。
  - 本文構造schemaの要否はbrief_generator実装時の将来判断である。
  - briefs/の粒度はMTGまたは診断サイクル単位である。
  - restricted_hr継承項目は通常ブリーフへ出力しない。
  - 秘匿情報の出力制御はbrief_generator＋validator責務である。

  **今回の合成判断（凍結規則の組み合わせ）：**
  - DEC-011によりManifest `briefs[].generated_at` は本体値の非正本キャッシュである。
  - brief frontmatterがbrief生成情報の正本である。
  - よってfrontmatterに `generated_at` を必須で持たせる。
  - `generated_at` はブリーフを生成した日時である。
  - `generated_from_registers_at` は、生成に使用したregister集合の基準時点である。
  - `generated_at` と `generated_from_registers_at` は別の意味を持つ。
  - Manifestには `generated_at` だけをキャッシュし、`generated_from_registers_at` やhashを複製しない。

  **今回の新規判断（凍結文書に具体構造がなく人間判断で確定）：**
  - schemaの必須項目を `schema_version` / `generated_at` / `generated_from_registers_at` / `brief_scope` / `source_mtg_session_ids` とする。
  - `brief_scope` は `mtg_session` / `diagnosis_cycle` の2値とする。
  - `mtg_session` の場合、`source_mtg_session_ids` は1件だけとする。
  - `diagnosis_cycle` の場合、`source_mtg_session_ids` は1件以上とする。
  - brief固有IDと `diagnosis_cycle_id` はv0.1では追加しない。
  - briefはManifest内の `relative_path` によって識別する。
  - `register_snapshot_hash` は任意で、少なくとも1文字の非空白文字を含むopaque stringとして場所だけ予約する。空白のみは認めない。
  - hash算法、対象register、結合順、canonicalization、encodingは固定しない。
  - `case_id` / `relative_path` / `sensitivity` / `filter_profile` 等をfrontmatterへ追加しない。
  - root `extensions` のみ許可する。
  - schemaはYAML parse後のJSON互換objectだけを検査する。
  - Markdown本文はschema検査対象外とする。
  - frontmatterはブリーフファイル先頭に必須とする。
  - frontmatter抽出・YAML構文・duplicate key検出はschema外責務とする。

  **frontmatter抽出契約（v0.1確定・extractor実装は別工程）：**
  - brief metadataを検査するMarkdownはfrontmatter必須。
  - UTF-8テキストとして扱う。
  - 1行目は単独の `---`。
  - BOM、先頭空行、先頭コメントは許可しない。
  - 次に現れる単独行の `---` を終了区切りとする。
  - 終了区切り欠落はextractor ERROR。
  - 空frontmatterはINVALID。
  - frontmatterはYAML mappingでなければINVALID。
  - 本文中に後から現れる `---` はMarkdown本文として扱う。
  - 2つ目以降のfrontmatter風ブロックは再抽出しない。
  - Markdown本文は空でもよい。

- 理由：
  - registerとブリーフを独立正本にしないため。
  - Manifestを再構築可能な索引として維持するため。
  - hash算法を凍結文書に反して先取りしないため。
  - 新しいdiagnosis_cycle ID体系を善意に増やさないため。
  - Markdown本文構造をv0.1 schemaへ膨張させないため。
  - frontmatterへ実顧客情報や機微情報を重複保持しないため。
- 採用しなかった案：
  - `register_snapshot_hash` を必須にする。
  - `register_snapshot_hash` をSHA-256へ固定する。
  - common schemaへhash定義を追加する。
  - `brief_id` を新設する。
  - `diagnosis_cycle_id` を新設する。
  - `case_id` をfrontmatterへ複製する。
  - sensitivityやfilter結果をfrontmatterへ持たせる。
  - Markdown本文をschema対象にする。
  - registerEnvelopeを使用する。
- 見直し条件：
  - brief_generatorを実装する。
  - register_snapshot_hash算法を正式決定する。
  - 診断サイクル固有IDが必要になる。
  - 顧客提示版／HR限定版等の複数brief種別を正式運用する。
  - Markdown本文構造を機械検査する必要が生じる。
  - frontmatter parserの正式実装を決定する。

### DEC-014｜工程ゲートを越える前に停止・再承認し、同一ゲート内の密結合修正は過度に分割しない
- 日付：2026-07-18
- 状態：確定
- 対象：Grow3 Knowledge OS全体の作業進行（設計・実装・記録の工程区分）
- 注記：本決定はDEC-015より先に成立した進行判断を、リポジトリへ後日記録したものである。DEC番号は判断の論理順を表し、commit順とは一致しない。
- 決定：

  **1. 基本原則**
  - 作業開始時に、今回扱う工程ゲート、対象成果物、許可する変更範囲、完了条件、今回進まない次工程を明示する。
  - 1つの作業単位では、原則として事前に宣言した1つの工程ゲートだけを扱う。
  - 工程ゲート完了後は、完了報告を行って一度停止する。
  - 前工程の成果物を人間が確認しないまま、次工程へ自動的に進んではならない。

  **2. 工程ゲートを越える場合**
  - 次工程へ進む場合は、前工程の完了報告後に、別の作業単位として変更範囲と完了条件を改めて宣言する。
  - 原則として翌セッション以降に行う。ただし「翌セッション」は翌日まで待つことを意味しない。
  - 同日・同一チャットであっても、次をすべて満たせば、新しい作業単位として再開できる。
    - 前工程が明示的に停止している
    - 前工程の成果物を人間が確認している
    - 次工程への進行が明示的に承認されている
    - 次工程の対象、変更範囲、完了条件、停止点を改めて宣言している
  - CursorやAIが、前工程の完了を理由に次工程を自動実行してはならない。

  **3. 同一ゲートとして扱う条件**
  - 次をすべて満たす複数の修正は、同一ゲート内の密結合した修正群として扱い、無意味に分割しない。
    - 同じ成果物または同じ設計判断を対象としている
    - 共通の完了条件で採否を判断できる
    - 新しい責務層へ進まない
    - 新しい実データ、外部依存または実行環境を必要としない
    - 変更範囲を事前に限定できる
    - 1つの横断diffとして一貫してレビューできる
    - 分割すると文脈再構築や取りこぼしのコストが増える

  **4. 新しい工程ゲートとする条件**
  - 次のいずれかに該当する場合は、新しい工程ゲートとして停止・再承認を必要とする。
    - 設計メモから実装へ進む
    - draftのレビューから凍結・DECISION確定へ進む
    - schema工程からvalidator工程へ進む
    - validatorのPhaseを越えて次Phaseへ進む
    - 架空fixture検証から実顧客データ検証へ進む
    - validatorからgenerator、skill、evalへ進む
    - 新しい責務層、依存ライブラリ、実行主体または出力契約を追加する
    - 事前宣言より変更対象や成果物の種類が広がる
    - 人間判断が必要な停止事項を実装判断として確定する
  - 「思考が乗っている」「軽そうに見える」ことだけを理由に、工程ゲートを越えてはならない。

  **5. 軽量タスク**
  - 実データや外部依存を必要とせず、相互に影響しない軽量タスクは、同一セッション内で連続して処理できる。
  - ただし、独立した目的を持つタスクは、作業範囲、差分確認、完了判定、commitを分離する。
  - 同一セッションで扱うことと、同一commitへ混在させることを同一視しない。

  **6. 判定基準**
  - 迷った場合は作業数ではなく、同じ成果物か、同じ責務層か、同じ完了条件か、同じ横断diffでレビューできるか、新しい人間判断を必要とするか、実データまたは外部依存が新たに必要かを基準とする。
  - 前4項目が同じで、後2項目が新たに発生しない場合は、同一ゲートとして扱える。
  - 新しい責務層、人間判断、実データまたは外部依存へ踏み込む場合は、新しい工程ゲートとして停止する。

- 理由：
  - 勢いは、密結合した論点を一貫して整理するための資産である。
  - 一方、勢いのまま次工程へ進むと、設計レビュー前の実装や変更範囲の拡大を招く。
  - 勢いそのものを止めるのではなく、工程ゲートを越える前に停止・再承認する。
  - 同一ゲート内を過度に分割すると、文脈再構築コストと取りこぼしが増える。
  - 作りすぎと刻みすぎの両方を防ぐ。
- 採用しなかった案：
  - 文字どおり1セッションにつき1作業へ限定する案。
  - 必ず翌日まで次工程へ進めない案。
  - 軽微な修正もすべて別セッションとする案。
  - 思考が乗っていれば工程ゲートを越えてよいとする案。
  - 同一セッションの変更をすべて同一commitへまとめる案。
- 見直し条件：
  - 同一ゲート判定が広く解釈され、作業範囲の拡大を止められない場合。
  - 過度な分割で文脈再構築コストや取りこぼしが増えた場合。
  - 実案件検証で最適な工程区分が異なると判明した場合。
  - Cursor、Codex等の実行環境に応じて「セッション」の意味が変わった場合。

### DEC-015｜organization-diagnosis validator v0.1の思想層凍結と実装境界
- 日付：2026-07-18
- 状態：確定
- 対象：`docs/organization-diagnosis_validator設計メモ_v0.1.md`、将来のorganization-diagnosis validator実装境界
- 決定：
  1. validator設計メモv0.1の思想層をfrozenとする。
  2. 文書全体は実装パラメータ確定までdraftとする。
  3. パラメータ層はimplementation-time decisionとする。
  4. 確定済み100責務をv0.1実装対象とする。
  5. NJ-01〜NJ-09はv0.1実装対象外とする。
  6. validatorは独立Pythonスクリプトとして実装する。
  7. pre-commitへ連携しない。
  8. validator全体三値（PASS／FAIL／UNVERIFIABLE）、rule evaluation outcome（適合／違反／検査不能／非該当／未実施）、finding emissionを分離する。
  9. 思想層は実装から変更しない。
  10. 思想層の変更が必要な場合は新しい設計判断を経る。
  11. machine-readableなJSON結果を出力する（正式schemaは実装段階）。
  12. 架空fixture検証後に実案件で検証する。
- 理由：
  - 判断前の論点をコードで先取りしないため。
  - 設計が実装から逆流して決まることを防ぐため。
  - リポジトリ検品と顧客データ検証を分離するため。
  - Dropbox等の外部filesystem依存をpre-commitへ持ち込まないため。
  - 思想を安定させつつ、実装でしか決められないパラメータを残すため。
  - 文書全体の完成状態と思想層の凍結状態を分ける方が正確なため。
- 採用しなかった案：
  - NJを含む109項目すべてをv0.1で実装する案。
  - validatorをpre-commitへ組み込む案。
  - rule evaluationをPASS／FAIL／UNVERIFIABLEの三値だけで表現する案。
  - CLIやJSON schemaを実装前にすべて固定する案。
  - WARNを0件にしてから凍結する案。
  - 意図的に残したパラメータ層のWARN 17件を例外台帳へ即時登録し、文書全体をfrozenにする案。
    - 不採用理由：例外台帳の識別粒度が決まっていない。凍結文書の当該表記を一括例外化すると検品を弱めるため。文書全体の完成状態と思想層の凍結状態を分ける方が正確なため。
- 見直し条件：
  - 実装で思想層の矛盾が発見された場合。
  - 初弾実案件で責務不足または過剰検査が判明した場合。
  - Dropbox等の外部filesystem挙動により実行方式の変更が必要になった場合。
  - NJ-01〜NJ-09のいずれかを採用する場合。
  - 他ツールからvalidatorを呼び出す正式契約が必要になった場合。
  - 実装パラメータが確定し、文書全体をfrozenへ移行する場合。

### DEC-016｜pre-delivery-check例外台帳v0.1の設計判断を凍結する
- 日付：2026-07-18
- 状態：確定
- 対象：`docs/pre-delivery-check_例外台帳設計メモ_v0.1.md`、`scripts/pre-delivery-check.sh` および例外台帳・回帰testの将来実装境界
- 決定：
  1. 設計メモの文書全体は、実装パラメータが未反映のため`status: draft`を維持する。
  2. 本DECISIONにより、例外台帳v0.1の設計判断を凍結する。実装パラメータは次の実装ゲートで確定する。
  3. 文書全体がdraftであっても、凍結済み設計判断を実装が黙って変更してはならない。変更が必要な場合は新しい設計判断を経る。
  4. A群（`soft-uncertainty-term`）の例外台帳は完全一致行方式を継続する。
  5. 台帳を論理5列 `path / expected_count / classification / reason / exact_line` とする。`exact_line`は4個目のTAB以降をすべて保持する。`reason`は必須とする。
  6. hard検出区分（`hard-placeholder-symbol-pair`／`hard-placeholder-triple-x`）は例外台帳へ登録できない。台帳読込時に拒否する。
  7. 台帳の不在、登録先不在、陳腐化、件数不足・超過、重複、不正classification、expected_count不正等をFAILとする。
  8. pre-commitはGit index上の本文・frontmatter status・既定台帳を同一snapshotとして検査する。明示指定台帳（`PRE_DELIVERY_UNCERTAINTY_REGISTRY`）は指定された実ファイルを読む。
  9. Stopフック・手動実行はworking tree上の本文・status・例外台帳を検査する。
  10. staged収集へリネームRを含める（`ACMR`）。本文検査対象が0件でも台帳全体整合を実行する。
  11. 検出、exact照合、expected_count計数は同一ソース・同一文脈フィルタを使用する。
  12. 通常成果物はA/B/Cすべてでfenced code blockを原則走査する。「記録形式」節の除外はDECISIONS.mdだけに限定する。
  13. Office文書（pptx／docx／xlsx）はexact-line台帳の対象外とする。層別statusをcheckerへ実装しない。
  14. 語彙外表現の検出限界をv0.1の受容済みリスクとする（下記「受容リスク」）。
  15. DEC-015と同様に、文書状態（draft）と設計判断の凍結を分ける。
- 理由：
  - 意図的保留表記を黙認せず、監査可能な狭い例外として管理するため。
  - 台帳登録行の文言変更、同件数の内容すり替え、既知検出語彙による回避を塞ぐため。
  - commit対象と検品対象を同一snapshotに揃え、index／working treeの非対称を防ぐため。
  - hard failureを例外台帳で黙認できないようにするため。
  - 実装パラメータ確定前に設計判断だけを固定し、実装からの逆流を防ぐため。
- 採用しなかった案：
  - ファイル×classification×件数だけで管理する案。
  - v0.1での安定識別子導入。
  - fenceへの退避による自己参照回避。
  - hard検出区分の例外登録。
  - reason内TABのescape／quote／非TSV化。
  - 4列台帳の暫定許容。
  - 単なる文字分断・同義語置換。
  - 台帳陳腐化をWARNのまま許容する方式。
  - 層別statusのchecker実装。
  - 正規化仕様なしでのOffice文書へのexact-line適用。
- 受容リスク：
  - v0.1では既知の検出語彙を使用するため、語彙外の同趣旨表現を機械検品だけで完全には検出できない。
  - この限界はv0.1で受容し、人間レビューとDECISIONによる意味確認を併用する。
- 見直し条件：
  - 語彙外表現による実際の検品漏れが発生した場合。
  - 同義語追加が反復し、語彙保守が不安定になった場合。
  - 台帳全体整合の性能問題が生じた場合。
  - exact台帳の追随コストが増大した場合。
  - reasonへTABを含む任意文字列を安全に保存する必要が生じた場合。
  - リポジトリ外ファイルを検査対象にする場合。
  - Office文書の検出基盤を統一する必要が生じた場合。
  - 実案件で工程区分や検品粒度の違いが判明した場合。
- 次ゲート：
  - 次ゲートはpre-delivery-checkの実装ゲートとする。
  - 実装は現行台帳の事前監査から開始する。
  - 先行手順：
    1. 現行台帳を新5列schemaで事前監査する。
    2. 全既存登録へreasonを付与する。
    3. 登録先不在・0件・件数不足を確認する。
    4. classificationを全件再確認する。
    5. parser・台帳・testを同一commitで切り替える。

### DEC-017｜正本OS frontmatterを最小5項目に限定し、DEC-012の抽出契約を流用する
- 日付：2026-08-04
- 状態：確定
- 対象：ルート直下の正本OSファイル5本、`schemas/knowledge/os_frontmatter.schema.json`、`scripts/knowledge_build.py`
- 決定：
  - frontmatterを付与する対象は `grow3-frameworks.md` / `grow3-training-design-os.md` / `grow3-hr-system-design-os.md` / `grow3-marketing-os.md` / `grow3-blog-concept-map.md` の5本とする。
  - 必須項目は `id` / `type` / `status` / `domain` / `metadata_source_hash` の5つ、任意項目は `related` のみとする。それ以外のキーはERRORにする。
  - `id` はファイル名から拡張子を除いた値と一致させる。
  - `type` は `os` / `map` の2値、`status` は `draft` / `canonical` の2値、`domain` は5値のenumとする。
  - frontmatter抽出契約（1行目が単独の `---`、BOM・先頭空行・先頭コメント不可、次の単独 `---` で終了、終了区切り欠落はERROR、本文中の後続 `---` は本文扱い）はDEC-012の契約をそのまま流用し、再設計しない。
  - YAMLは汎用parserを使わず、`key: scalar` と `key: [a, b]` のみを受理する厳格なサブセットとする。サブセット外は黙って解釈せずERRORにする。
  - `docs/` 配下の既存設計メモは独自のfrontmatter規約（日本語キーを含む）を持つ確定済み文書であり、本schemaを後付けで強制しない。INDEX生成時はbest-effortで読み、解釈できなければ「—」として扱う。
- 理由：
  - 既にfrontmatter運用の実績があるDEC-012パターンを流用し、ゼロから設計しないため。
  - 最初から大量のタグを作ると、以後の整理作業が人力で増えるため。
  - 汎用YAMLの部分実装を持つと、受理できる記法の境界が曖昧になり事故の温床になるため。
  - 既存の確定済み文書へ新規約を遡及適用すると、依頼範囲外の変更になるため（第0原則）。
- 採用しなかった案：
  - 外部YAMLライブラリへ依存する案。
  - `docs/` 配下も同一schemaへ統一する案。
  - `tags` / `owner` / `updated_at` 等を初期から持たせる案。
  - `grow3-blog-writing-context.md` や `grow3-coaching-training-os.md` へ同時に付与する案（実装仕様書Cの名指し5本を超えるため見送り）。
- 見直し条件：
  - 正本OSファイルが増減する。
  - `domain` のenumに収まらない領域が生じる。
  - `docs/` 配下も機械検査対象にする必要が生じる。

### DEC-018｜metadata stalenessはhash一致で判定し、機械判定する構造的変化を5項目に限定する
- 日付：2026-08-04
- 状態：確定
- 対象：`metadata_source_hash`、`scripts/knowledge_build.py`、`scripts/knowledge-structure-snapshot.json`
- 決定：
  - 本文hashと `metadata_source_hash` が不一致ならSTALEとする。
  - hash算法を本Phaseで確定する：frontmatter終了区切りの直後から末尾までを対象とし、改行をLFへ統一 → 末尾の空白を除去 → 末尾にLFを1つ付与 → UTF-8で符号化 → SHA-256 → 小文字hexに `sha256:` を前置する。
  - DEC-012が `register_snapshot_hash` の算法を意図的に特定しなかったのとは別に、本項目は算法を固定する。両者を同一視しない。
  - STALE時に機械判定する構造的変化は `domain` / `related` / `type` / `status` / 主要見出し（H2）の5項目のみとする。該当すればSTRUCTURAL_CHANGEとしてWARNする。
  - 構造baselineは `scripts/knowledge-structure-snapshot.json` に保持し、frontmatterへは持たせない。
  - 過去30日のmetadata再生成回数を記録し、月次サンプル監査の候補選定に使う。それ以上の用途に使わない。
- 理由：
  - 安価・決定的に判定できる構造的変化に限定し、判定の再現性を確保するため。
  - hash算法を定めないまま運用すると、STALE判定そのものが再現しなくなるため。
  - frontmatterを最小に保つため、構造baselineは別ファイルへ分離する。
- 採用しなかった案：
  - Summary本文の意味的な変化量（semantic drift）を検知する案。
  - embedding／LLMによる意味比較を用いる案。
  - Vector DB／RAGを導入する案。
  - 構造baselineをfrontmatterへ持たせる案。
- 見直し条件：
  - 構造的変化の5項目では取りこぼす実害が確認される。
  - 再生成回数の記録が監査以外の用途で必要になる。

### DEC-019｜STRUCTURAL_CHANGE WARNを承認フローの起動トリガーそのものとして定義する
- 日付：2026-08-04
- 状態：確定
- 対象：`status` の遷移、`knowledge_build.py build --approve`、canonical化の権限
- 決定：
  - WARNは独立した品質判定ではなく、human approvalを起動する通知トリガーそのものとする。二重ゲートにしない。
  - STRUCTURAL_CHANGEを検知した場合、`build` は当該ファイルの `metadata_source_hash` を更新しない。人間が `--approve <file>` を与えたときのみ更新する。
  - canonical authorityはGitHubだが、canonical化のauthorityは人間である。Claudeが生成したcanonical候補は承認まで `draft` に留まる。
  - 新しい承認フローは作らず、DECISIONS.mdによる既存のADR運用（構造的変更は人間承認のうえ記録する）の延長として扱う。
- 理由：
  - WARNと承認を別ゲートにすると、警告が出ているのに承認済みという中間状態が生まれ、正本の信頼性が落ちるため。
  - 承認機構を新設せず既存運用に載せることで、人力の運用コストを増やさないため。
- 採用しなかった案：
  - WARNを品質スコアとして別途集計する案。
  - 承認用の新しいワークフロー・ラベル体系を新設する案。
  - 構造的変化でも自動でhashを更新し、事後に通知する案。
- 見直し条件：
  - 承認待ちのまま滞留する運用上の不都合が生じる。
  - 複数人が承認権限を持つ運用へ移行する。

### DEC-020｜INDEX生成とリンク検査の対象を正本OS層に限定し、Routerを導入しない
- 日付：2026-08-04
- 状態：確定
- 対象：`INDEX.md`、`docs/INDEX.md`、`scripts/knowledge_build.py`
- 決定：
  - INDEX自動生成とリンク検査の対象は、リポジトリ直下の正本OS層と `docs/` 層に限定する。`clients/` `marketing/` `.claude/` は対象外とする。
  - `_` で始まるファイルは `.gitignore` 済みの一時作業ファイルであり、INDEXにもリンク検査にも載せない。
  - INDEX.mdは生成物であり手で編集しない。`check` は内容が古ければERRORにする。
  - リンク検査は相対リンクの参照先存在のみを見る。外部URL・アンカーのみのリンク・コードフェンス内・画像は対象外とする。
  - 本格的なRouter（confidence分類・multi-domain fallback・回帰テスト・holdout・provenance manifest）は導入しない。現規模ではINDEX + grep/searchで足りる。
- 理由：
  - 正本OSが6本程度の規模でRouterを持つと、維持コストが便益を上回るため。
  - 顧客成果物ディレクトリへ生成物を置くと、納品物と内部生成物の境界が曖昧になるため。
- 採用しなかった案：
  - リポジトリ全体を対象に各ディレクトリへINDEXを生成する案。
  - `marketing/` を対象に含める案。
  - 外部URLの到達性を検査する案。
- 見直し条件：
  - canonical本数が30を超える。
  - `canonical_not_found`／`fallback_used` が月2件以上になる。
  - `multi_domain` が継続的に発生し、INDEX改善では解決しないと判明する。
  - （いずれも検討開始のトリガーであり、件数到達で自動導入するわけではない。）

### DEC-021｜search-friction記録を3タイプに限定し、機械集計専用とする
- 日付：2026-08-04
- 状態：確定
- 対象：`logs/search-friction.yaml`、ClaudeのVALIDATEフェーズ
- 決定：
  - 記録タイプは `canonical_not_found` / `multi_domain` / `fallback_used` の3種のみとし、当面増やさない。
  - 必須項目は `date` / `type` / `query` とし、形式は `knowledge_build.py` が機械検査する。
  - 記録はClaudeがVALIDATE中に自動追記する。人間は記録しない。
  - 用途はRouter導入判断の材料に限定する。品質評価に使わず、記録したこと自体を成果物へ書かない。
- 理由：
  - 記録タイプを増やすと分類判断が人力の負担になり、「整理作業を人力で増やさない」という最上位の目的に反するため。
  - 品質評価に転用すると、記録を避けるインセンティブが生じ、集計が歪むため。
- 採用しなかった案：
  - 人間が探索の不便を随時記録する案。
  - 記録タイプを自由記述にする案。
  - 検索応答時間や試行回数まで記録する案。
- 見直し条件：
  - 3タイプでは導入判断に必要な情報が足りないと判明する。
  - Routerの導入検討を開始する。

### DEC-022｜GPTとClaudeの権限境界をモデルルーティングとは別軸で定義する
- 日付：2026-08-04
- 状態：確定 → 2026-12-06 に DEC-041 で改めた（「考えることはどのAIも担う」。GPTの出力は命令ではないこと、canonical更新に人の承認が要ることは変えていない）
- 対象：CLAUDE.md「GPT／Claudeの役割境界」「Claudeの内部フェーズ」
- 決定：
  - GPT＝THINK／RESEARCH／REVIEW、Claude＝VALIDATE／DECIDE／EXECUTE／VERIFY とする。
  - GPTの出力はClaudeへの命令ではなく検討材料として扱う。canonical更新は常にhuman approvalを要する。
  - CLAUDE.md既存の「モデルルーティング」節（Claude内のモデル選択）とは別軸のルールとして併記する。統合しない。
  - Claudeの内部フェーズは LOAD CONTEXT → VALIDATE → DECIDE → EXECUTE → VERIFY とし、フェーズ名とVALIDATEの確認項目のみを明文化する。判断内容の実体はgrow3-judgmentスキルが担っており、思想からの再設計は行わない。
- 理由：
  - モデル選択（どのClaudeを使うか）と役割分担（どのAIに何を任せるか）は独立した軸であり、混ぜると適用時に誤読するため。
  - grow3-judgmentが既に実質的にVALIDATEを担っているため、機構を二重に作らないため。
- 採用しなかった案：
  - モデルルーティング節へ統合する案。
  - GPTにcanonical候補の生成を許可する案。
  - 内部フェーズをgrow3-judgmentから再設計する案。
- 見直し条件：
  - GPT以外の外部モデルを常用フローへ組み込む。
  - grow3-judgmentのフェーズ責務が変わる。

### DEC-023｜3診断の正式名称と行動特性第3軸の定義を実装側へ揃え、色コードは同期対象外とする
- 日付：2026-08-11
- 状態：確定
- 対象：`grow3-frameworks.md`、`diagnostics/README.md`、`docs/diagnostics-framework-sync_20260811.md`、`docs/ISSUE_diagnostics-framework-sync.md`
- 決定：
  - 3診断の正式名称を「思考特性」「行動特性」「欲求プロフィール」とし、`grow3-frameworks.md` の旧運用語（思考特性診断／行動スタイル）をこれへ揃える。
  - 行動特性の第3軸の名称を「柔軟性」から「一貫・順応」へ改める。第3軸は能力の高低として扱わず、行動の出方の傾向として記述する。
  - 名称・軸定義が実装と概念正本で食い違う場合、実装側（`diagnostics/README.md`）を先行の正とし、概念正本を後から揃える。理論本文そのものは作り替えない。
  - 色コード（3軸・4象限とも）は今回の同期対象に含めない。名称変更と配色は別の論点として扱う。
  - 見出し `行動スタイル3軸` → `行動特性3軸` によるSTRUCTURAL_CHANGEを承認し、`build --approve grow3-frameworks.md` で `metadata_source_hash` を再生成した。
- 理由：
  - 2026-08-11に3診断を本番確定したため、画面上の正式名称が先に確定した。概念正本が旧語のままだと、成果物生成時にどちらの語が出るか不定になるため。
  - 「柔軟性」の旧説明が強弱を優劣（協調的・優柔不断／意志が固い・頑固）として記述しており、診断の設計思想と矛盾していたため。
  - 配色は画面設計側の判断であり、同期メモに指示がない。指示のない項目まで善意で変更しないため。
- 採用しなかった案：
  - 概念正本の記述を正として実装側の表示名を戻す案。本番確定済みのため採らない。
  - 名称変更に合わせて第3軸の色を変更する案。同期メモに指示がなく、論点が別のため今回は採らない。
  - 3診断の相互関係（3レンズとして扱う）の記述を同じコミットで追記する案。正式名称・軸定義の同期に限定するため見送る。
- 見直し条件：
  - 診断の設問数・軸構成が変わる。
  - 画面上の正式名称が再び変更される。
  - 配色を含めた診断UIの再設計を行う。

## 2026-08-04 構造承認記録：ある製造業の会社の研修設計を契機とする追記の合流に伴うSTRUCTURAL_CHANGE承認

DEC-019の承認フローに基づく機械的な承認記録であり、新しい設計判断ではない。

- 対象：`grow3-frameworks.md`、`grow3-training-design-os.md`
- 契機：origin/main側で2026-07-23に追加された暗黙知循環フレームワーク
  （5df4da9 / 76895fc / 80c4d7a）を `--no-ff` で合流したこと。
- 検知内容：両ファイルとも主要見出し（H2）が増えたためSTRUCTURAL_CHANGE。
  追加H2は `暗黙知を組織の力に変える循環（言語化・構造化・モノサシ化・内面化）`
  および `更新履歴`。domain／related／type／statusの変更はない。
- 承認：`knowledge_build.py build --approve` の2ファイル指定で
  `metadata_source_hash` を再生成した。
- 位置づけ：追記内容そのものは合流前に既にorigin/mainで確定していた本文であり、
  本記録はその本文をPhase 1のstaleness機構へ取り込むための承認である。
  内容の妥当性判断を新たに行ったものではない。

## 2026-07-11 AI運用の判断基準を grow3-judgment スキルとして確立
1. 承認済み最新版を正とし、依頼範囲外を善意で変更しない（第0原則）。
   改善案は本文反映ではなく別途提案とする。
2. 採点は常時発動しない。明示依頼、複数案比較、または点数化が判断を
   明確にする場合に限定し、可否確認・違和感確認では結論と理由から
   直接答える。
3. 研修レビューの評価軸は固定しない。参加型はcoaching-trainingの3軸、
   知識習得型は汎用5軸を、タイプ判定後に選択する。

### DEC-024｜知識体系を Reference／OS／Business の3層に分け、OSを接続点として扱う

- 日付：2026-08-17
- 状態：確定（2026-08-17 承認。判断材料：実ファイル1,805行への分類、Reference維持の合理性、OS／Businessの既存正本不在、残り物に第4層が現れないこと、参照・build・INDEXとの互換性確認、中身のcanonical化との分離）。本DECは3層アーキテクチャという「器」の判断であり、`grow3-support-os.md`／`grow3-business-model.md` の中身の仮説を承認するものではない
- 対象：`grow3-frameworks.md`、`grow3-support-os.md`（新規）、`grow3-business-model.md`（新規）
- 決定：
  - 知識体系を Reference（What：道具の定義）／OS（How・When・Why：見立ての型）／Business（For whom・How delivered：届け方）の3層に分ける。OSがReferenceとBusinessをつなぐ接続点であり、3ファイルは横並びではない。
  - Reference層は既存の `grow3-frameworks.md` が該当し、ファイル名・第2部・第3部は変更しない。第1部「発見した構造」の正本も `grow3-frameworks.md` に置いたままとし、移管は予定化しない（参照事故・検索摩擦が出たときにだけ再検討）。
  - 新規2本は `status: draft` で追加する。canonical化は2本で別々のゲート（support-os＝遡及検証＋1判断点の前向き検証／business-model＝Grow3自身の実商流での検証）を経た人間承認による。
  - 道具の定義は Reference にのみ書き、OS・Business は `[→F:○○]` で参照する。正本は一か所、他はリンク。
  - 読む順番は OS概要 → Reference → OS本体とし、道具から入らない。
  - 新規追加ルール：再利用可能なモデルそのものはReference、使い方・つなぎ方はOS、特定案件・研修の型は各実装OSに置く。
- 理由：知識の種類（何を知っているか／どう考えるか／どう価値として届けるか）が違うものを一ファイルに置くと巨大化し、参照時に不要な文脈を読む負荷が生じるため。ファイル名変更は `MANAGED_FILES` 固定・17ファイルからの参照・DEC-020（Router不導入）と衝突するため避けた。残り物を洗った結果、第4の知識種類は現れず、粒度・適用先の違いに収まった。
- 採用しなかった案：3本を新規作成し `grow3-frameworks.md` を索引ファイルにする案（実質的なrename）／レンズ・翻訳・解像・動態の4分類でA〜Gを再編する案（分類軸が違うため第二索引として併置）／第1部を今回同時に移管する案（参照17箇所の横断変更になるため）／2本のcanonical化を同一ゲートにする案（検証手段が異なるため）。
- 付随：`MANAGED_FILES` の5本→7本化はDEC-017の改定として別コミットで扱う。
- 見直し条件：新規2本のいずれかが canonical に昇格する／`[→F:]` 参照の記法変更を伴う第1部移管を行う／canonical本数が増えて `MANAGED_FILES` の運用が変わる。

### DEC-025｜stepmail 7通の正本確定と不採用案の保管場所を記録する

- 日付：2026-08-20
- 状態：確定（2026-08-20 承認。実質の判断は 2026-07-11 のコミット 61a71ab・18f8a9a・e3eaa83 で確定済みであり、本DECはその事後記録＋不採用案2ファイルの移設）
- 対象：`marketing/stepmail/stepmail-7通_正本_2026-07.md`、`marketing/stepmail/単発配信_WS案内_20260903.md`、`marketing/stepmail/不採用案/`（新設）
- 決定：
  - ステップメール7通の正本は `marketing/stepmail/stepmail-7通_正本_2026-07.md`（Benchmark Email 配信中の本番原稿）とする。
  - 第7通へのワークショップ接続CTAは不採用とし、WS案内は単発配信（`marketing/stepmail/単発配信_WS案内_20260903.md`）で行う。
  - 不採用案2ファイル（`2026-07-11_stepmail-7通_本文案.md`／`2026-07-11_stepmail-07_改訂案_WS接続.md`）は削除せず、`marketing/sns/` から `marketing/stepmail/不採用案/` へ移設して保管する。不採用理由の一次記録として価値が残るため。
- 理由：2つの設計判断（正本の所在・WS接続不採用）が DEC 番号を持たず各ファイルの frontmatter にのみ存在し、ファイルを消すと判断の記録ごと消える状態だったため。また、ステップメール素材が `marketing/sns/`（SNS本番フォルダ）に置かれ posting-calendar にも載らない宙ぶらりんで、DEC-020 により `marketing/` はリンク検査・INDEX 対象外のため、参照ゼロの孤立が機械検出されない。
- 採用しなかった案：現状維持＋DEC昇格のみ（配置の誤りが残る）／2ファイルの削除（参照ゼロで壊れるリンクはないが、不採用理由の一次記録が失われる）。
- 見直し条件：ステップメールの改訂で正本が置き換わる／`marketing/` がリンク検査・INDEX の対象になる（DEC-020 の見直し）。

### DEC-026｜研修の学習機構と現場語化原則を収録し、SSR原典に合わせ第3部の分類名を修正する

- 日付：2026-08-23
- 状態：確定（小林裕司氏承認）
- 対象：`grow3-frameworks.md`、`grow3-training-design-os.md`、`grow3-support-os.md`
- 決定：
  - 研修の定義・介入境界・学習の最小機構・返りの三人の読み手・仮想体験ゲームとSSRの機能を、研修設計OSへ収録する。9/7実施後まで待つという保留条件は解除するが、既存の段階判定による実施後検証は継続する。
  - SSR Referenceには、8/19に原典確認したスパイラルリンク、リンクのつながり／切れ目、認識のズレ、出典を追加する。Grow3側の仮説はSSRの原典事実へ混ぜない。なお、接続するフレーム欄に加える「認知の非対称性（Grow3）」の1行は、SSR原典の事実ではなくGrow3側の索引追記であり、同一概念ではない旨の限定を付して区別する。
  - 第3部の分類名を「Grow3固有」から「Grow3が使う中核モデル・診断」へ改める。これはReference／OS／Businessの3層構造や第3部の物理的配置を変える判断ではなく、DEC-024のうち「第3部は変更しない」を分類名に限って改定するものとする。
  - 現場語化は「現場語の粒度は、理論の分類ではなく次の行動で決める」を原則とし、打ち手が同じなら畳み、打ち手または誤読の帰結が違うなら分ける。
- 理由：
  - 現行の研修設計が既に使っている学習機構を明文化し、会話だけに残さないため。
  - SSRをGrow3固有と読ませる分類名と、原典確認済みの出自が矛盾しているため。
  - 内部理論の精緻さを保ちながら、現場で次の行動が変わる粒度へ翻訳する判定基準を共通化するため。
- 採用しなかった案：
  - 9/7実施後まで学習機構の収録を保留する案。
  - SSRの原典事実とGrow3の研修上の解釈を同じReference節へ混在させる案。
  - 第3部の配置そのものを変更する案。
- 見直し条件：
  - 実施後の返りが、今回記載した学習機構では説明できない。
  - 発見の所有権を守る三値判断が、複数講師で再現できない。
  - 現場語を畳んだことで、異なる打ち手や重大な誤読が生じる。

### DEC-027｜training-design SKILLをコピー型からルーティング・手順型へ変更する

- 日付：2026-08-23
- 状態：確定
- 対象：`.claude/skills/training-design/SKILL.md`
- 決定：
  - training-design SKILLを、研修設計原則を複製する「コピー型」から、正本を必ず読み込ませる「ルーティング・手順型」へ変更する。
  - 研修の定義・設計思想・学習原則は `grow3-training-design-os.md` を唯一の正本とする。理論・フレームの定義の正本は `grow3-frameworks.md`。
  - SKILL.mdは、発火条件（frontmatter）、必須読込順序、採点資産の振り分け、実行手順、使い分け、停止条件、完了時検証のみを保持する。
  - 正本本文（設計哲学・学習の最小機構・ワークの型・採点軸等）はSKILL.mdへ再掲しない。
  - 採点は実在資産へルーティングする：`grow3-judgment` references/training-review.md で研修タイプを判定し、参加型は coaching-training スキルの3軸、知識習得型は training-review.md の一般5軸を使う。
- 理由：
  - コピー型は正本の更新のたびにドリフトが再発する。実測では、DEC-026の正本更新直後にSKILLとの類似度が0.886→0.734へ低下し、新規6概念（研修の定義・介入境界・学習の最小機構・三人の読み手・仮想体験ゲーム・発見の所有権）がSKILL側に1つも存在しない状態になった。
  - `financial-analysis` スキルが既に「正本を複製せず、ルーティングと手順のみを持つ」型で運用されており、既存実装例として参照した（構造は training-design の役割に合わせて再設計し、機械的コピーはしていない）。
- 採用しなかった案：
  - 同じ原則をSKILLへ同期し続ける案（更新のたびにドリフトが再発するため）。
  - 採点軸の正本 `grow3-training-scoring-axes.md` を新設してから参照する案（今回のスコープ外。基準書の新設は standards-authoring を適用する別変更単位）。
- 付随確認事項（2026-08-23確認・今回は対処しない）：
  - `grow3-training-scoring-axes.md` は現物にもgit全履歴にも存在しない（追加・削除の記録なし）。
  - 現在の採点資産は、参加型3軸（`.claude/skills/coaching-training/SKILL.md`）と知識伝達型5軸（`.claude/skills/grow3-judgment/references/training-review.md`）に分かれている。
  - 今回は実在資産へルーティングし、架空の正本は新設しない。
  - `grow3-training-design-os.md` 内（185行・201行）および `.claude/skills/coaching-training/SKILL.md` 内（11行・148行）に残る `grow3-training-scoring-axes.md` への参照切れの修正、または採点軸の正本統合は、基準書を扱う別変更単位として判断する。
  - この参照切れは search-friction の canonical_not_found に相当するが、`logs/search-friction.yaml` は本変更単位の対象外指定のため追記していない（本DECと完了報告を記録先とする）。
- 見直し条件：正本参照方式によって、実行時の読込漏れ・性能低下・判断不能が実際に発生した場合。

### DEC-028｜研修採点の参照切れ4箇所を実在資産へのルーティングで修復する

- 日付：2026-08-23
- 状態：確定
- 対象：`grow3-training-design-os.md`（第6部・運用メモ）、`.claude/skills/coaching-training/SKILL.md`（位置づけ・運用メモ）
- 決定：
  - DEC-027で確認された、存在しない `grow3-training-scoring-axes.md` への運用上の参照4箇所を修復した。
  - 存在しない採点軸ファイルは新設しない。
  - 現在の実在資産による分岐を正式な参照先とする：`.claude/skills/grow3-judgment/references/training-review.md` で研修タイプを分類→参加型・行動変容型は `.claude/skills/coaching-training/SKILL.md` の参加型3軸→知識習得型・短時間講義は `training-review.md` の一般5軸→案件固有軸があれば追加。迷った場合は推測せず研修タイプ判定へ戻る。
  - 参加型3軸と知識習得型5軸の統合は、今回決めない。
  - 参照切れ修復と採点基準書の新設・統合は、変更単位を分ける（後者は standards-authoring の6工程を適用する別変更単位）。
  - DEC-027等、過去の事実を記録した歴史的言及は削除・置換しない。
- 理由：存在しない単一ファイルへの参照が採点時の停止要因になっており、確定済みの採点ルーティング（training-design SKILLへ収録済み）を正本OS側・coaching-training側にも反映して整合させるため。
- 採用しなかった案：
  - 存在しないファイルへの参照を残す案（採点のたびに停止が発火する）。
  - 実体のないファイルを参照解消のためだけに新設する案（内容の裏付けなく正本を作ることになる）。
  - 今回の修復と同時に採点軸全体を再設計する案（基準書の改訂は standards-authoring の工程を要する別変更単位）。
- 見直し条件：採点軸の単一正本化が必要かどうかは、重複更新・判定不整合・第三の研修タイプの出現などの実害が確認された場合に再検討する。

### DEC-029｜Practice Lens（業種横断の観点カード）を `schemas/practice-lens/` と `practice-lens/` に追加する

- 日付：2026-10-10
- 状態：確定
- 対象：`schemas/practice-lens/`、`practice-lens/`（agents／framework／industries／library／tools）
- 決定：
  - 設計は凍結済みの v0.2.2 をそのまま取り込む。カード・schema・rubric・エージェント定義の内容は変更しない。例外は、取り込み時に配置に合わせて行った次の修正のみとする。
    - `tools/schema_check.py` のパス指定（リポジトリ直下基準への変更と、表示パスの区切り文字の統一）
    - `practice-lens/` 配下の文書内のパス表記
    - `framework/sources.md` の旧設計の記述1行の訂正
  - organization-diagnosis には手を入れず、common.schema.json の部品（日時・拡張領域・機密度・各ID）を `$ref` で借りる。`$id` は DEC-010 の規約に沿い `https://grow3.jp/schemas/practice-lens/v0.1/` とする。
  - 公開側は、顧客に紐づく記録を持たない。カード・schema・検査ツールに加え、エージェント定義・rubric・出典台帳・業種調査（公的資料に基づくもの）を置く。顧客Evidenceに紐づく promotion record と切り出し記録（edition）は非公開の案件領域に置き、公開リポジトリに `library/editions/` は持たない。
  - 検査は4ゲート（schema／rubric／provenance／cases_count）。正式Library（`library/lens_library.json`）の採用は Grow3 が判断し、最初の1枚の採用時に作る。
  - tools は `practice-lens/` を基準フォルダとして動く。`schema_check.py` は `schemas/organization-diagnosis/common.schema.json` をリポジトリ内の正本から読む。
- 理由：カードは case 横断で、case_id 必須の既存 registerEnvelope に入らない。common.schema.json の enum を変えずに済ませる。公開リポジトリに顧客由来の情報を持ち込まない。
- 採用しなかった案：
  - registerType に `observation_cards` を足す案（common を触ることになり、DEC-014 が別途要る）。
  - Pattern register に載せる案（「2件以上の反復」という定義を汚す）。
  - リポジトリ直下に tools／framework／agents／library／industries を展開する案（直下の名前の衝突と混在を避けるため）。
- 見直し条件：正式Libraryに最初のカードを採用するとき。promotion record の運用を非公開領域で始めるとき。

### DEC-030｜through-line（一本線の支援プロセス）を `through-line/` と `schemas/through-line/` に追加する

- 日付：2026-10-11
- 状態：確定
- 対象：`through-line/`（agents／framework／fixtures／proposals／tools）、`schemas/through-line/monosashi.schema.json`
- 決定：
  - through-line v0.3.4 を取り込む（v0.3.3 から、架空の発言の言い回しだけを直したもの）。これは、数字 → 流れ → 現場 → 因果 → 制約 → 判断 → 人 の一本線を、organization-diagnosis の register の上でつなぐ**実験的な支援プロセス**であり、**実案件での検証は済んでいない**。検査（L1〜L12・M1〜M6）が確かめているのは、架空の1例と、それをわざと変えた例でのつながりだけである。
  - organization-diagnosis には手を入れない。register の形は organization-diagnosis の schema が決め、through-line はその上に一本線の約束だけを載せる。
  - モノサシ台帳の schema（`monosashi.schema.json`）は、organization-diagnosis から独立させて `schemas/through-line/` に置く。理由は、organization-diagnosis の register には規範（こう判断する）を置く場所がなく、registerType を足すと common.schema.json を変えることになるため。部品（caseId・日時・各ID・extensions）は common.schema.json から `$ref` で借りる。`$id` は DEC-010 の規約に沿い `https://grow3.jp/schemas/through-line/v0.1/` とする。
  - `fixtures/fictional-signage/` は**架空のテストデータ**である（実在の会社・人物とは無関係。数値・発言・日付・聞き取り結果・認定はすべて架空）。実案件の register とモノサシ台帳（`monosashi.json`）は顧客に紐づく記録なので、公開リポジトリには置かず、非公開の案件領域に置く。
  - `proposals/`（`constraint_calc.py` と指標定義書 6-1 の追補案）は、**財務側への未採用の提案**である。正本の `financial_calc.py` と `docs/financial-analysis_指標定義書_v0.2.md` は変えない。採否は、財務側で別に判断して記録する。
  - モノサシを評価（等級別の期待行動）に使ってよいかは、人事制度設計OSの確認を経てから判断する。through-line の schema と検査が見るのは形だけである。
  - 確定前の別コンテキストレビューは、GPT による実物レビュー（v0.1.1〜v0.3.3 の6回）で行った。
- 理由：一本線の約束を、organization-diagnosis の凍結済み設計と common.schema.json を変えずに試せる形で持つため。公開リポジトリに顧客由来の情報を持ち込まないため。財務の正本を、検証前の提案で動かさないため。
- 採用しなかった案：
  - organization-diagnosis に registerType（モノサシ）を足す案（凍結済みの common.schema.json を変えることになる）。
  - `constraint_calc.py` を `financial_calc.py` に直接入れる案（財務側の判断と検証の前に正本を変えることになる）。
- 見直し条件：実案件で最初に一本線を通すとき。財務側が proposals の採否を決めたとき。モノサシを評価に使う最初の判断をするとき。

### DEC-031｜judgment-discovery（判断基準の発見・共有・活用の検討）を `judgment-discovery/` に追加する

- 日付：2026-10-30
- 状態：確定（取り込みの判断のみ。方法論の妥当性は未検証で、中身を正本として承認するものではない）
- 対象：`judgment-discovery/`（00〜10、README、agents/）
- 決定：
  - 検討用の下書きとして取り込む（正本ではない）。現場での試行は0件、文献はすべて検索結果の要旨確認のみ（本文確認0件）。
  - 取り込み作業では既存資産を変更しない。既存資産への変更案は `10_最終報告.md` §3 の表に分離し、採否はその表を正とする（ここに再掲しない）。採用した変更案の反映は、差分確認後に別途行う。承認済み文書から judgment-discovery を参照する場合は、本文ではなく末尾の注に隔離し、下書き・未試行・フォルダ名は仮であることを明記する。
  - 変更案 #11（研究ダイジェストのクエリ追加）は、このリポジトリ内に反映対象が見当たらないため、ダイジェスト側（Drive）で別途実施する（未実施）。
  - 事例はすべて仮想事例。実案件の記録（register・モノサシ台帳）はこのリポジトリに置かず、非公開の案件領域に置く。
  - 確定前の別コンテキスト査読は、議論に加わっていないエージェントによるレビュー（2026-10-25、指摘20件）で行った。
- 理由：過去の新規フォルダ（DEC-029・DEC-030）と同じく、追加の経緯と位置づけを記録に残すため。
- 採用しなかった案：
  - through-line や支援OSへ直接統合する案（未試行の手順を承認済み資産に混ぜることになる）。
  - 正本（canonical）として取り込む案（試行0件・要旨確認のみの水準で、正本の条件を満たさない）。
- 見直し条件：08 の小規模検証（1社・1判断点・2か月）を実施した場合、その結果が出たとき。保留とした変更案の採否を決めるとき。フォルダ名を確定するとき。

### DEC-032｜研修設計OSに「第1部の原則を確かめる問い」を加え、練習の型や問いの渡し方を条件付きで明記する

- 日付：2026-10-31
- 状態：確定（小林さんが最終文案を確認・承認。2026-10-31）
- 対象：`grow3-training-design-os.md`（第1部「設計哲学」の「体験→名前→実験」に1文、第6部「品質基準（採点）」に段落、更新履歴）、`.claude/skills/coaching-training/SKILL.md`（参照2行）、`.claude/skills/grow3-judgment/references/training-review.md`（参照2行）
- 決定：
  - 第6部に、第1部の原則（学習の最小機構・体験→名前→実験・発見の所有権）をレビューで確かめる3問を加える。新しい採点軸ではなく、配点は変えない。所見は回答の先頭に書く。
  - 練習の型や問いを先に渡すかは、「先に渡さなくても意味のある試行ができるか」「先に渡すと参加者が考える・気づく機会を奪わないか」の2点で判断する（経験の有無では決めない）。型がないと試行が成立しない場合や、安全・正確性のために必要な場合は、必要最小限の型や観察の視点を先に渡してよく、理由を研修設計に一行残す。一律に求めも禁じもしない。
  - 研修の目的・全体の構造の説明は原則先に説明してよい。参加者に考えさせたい・発見させたい核心を先取りする場合は除く。研修の中核概念は、用語の形でも「先に渡してよい定義」に入れない。
  - 第1部に足すのは1文だけ（条件の詳細は第6部の3問目）。
  - スキル（coaching-training・training-review）は該当行を直さず、正本への参照を足す。training-review の「評価軸の選定」の参照は参加型・知識習得型の両方に係る位置に置き、研修の目的や学習方法に応じて当てる（すべての研修に「先に体験」を一律に求めない）。
  - `grow3-coaching-training-os.md` 第5部の「講義→ミニ練習」は一律に否定しない。コーチング研修OSは変更しない。
  - 「言葉が一致しただけでは先取りとしない」という判断は、正本に入れず、スライド部品庫の「研修の検品の基準」の判断例にだけ記録する。
  - 検品の基準（スライド部品庫）の練習の型の先渡しの扱いは、この正本の承認後に、正本と整合するように直す（変更案を小林さんに見せてから）。
  - 反映前の控え：スライド部品庫 `作業用\_正本控え_20261031\`。反映後、控えとの差分で指示の箇所だけかを確かめた。`knowledge_build.py build` は STALE（構造的変化なし）で、照合用の値を再生成した。同じビルドで、以前から古くなっていた `docs/INDEX.md` も再生成された（docs の既存2ファイルの行が足された）。
- 理由：既存の原則（体験→名前→実験ほか）が、通常の研修レビュー（training-review／coaching-training）で確実に使われるようにするため。見本研修（管理職向け・部下の話を聴く1on1）の設計段階の検品で、経験より先の答え・定義の提示や練習の問いの先渡しが、通常のレビューでは指摘されなかった。
- 採用しなかった案：
  - 練習の前に型や問いを渡すことを一律に禁じる案（実績のある「講義→ミニ練習」まで否定することになる）。
  - スキルの該当行（「型を知る→小さく試す→本番」「理解→試行→…」）を書き換える案（過去の採点との比較を保つため。実案件で矛盾が出たら再検討する）。
  - 第1部に条件を詳しく書く案（第1部は原則を短く書く節のため、詳細は第6部に置いた）。
- 見直し条件：実案件で、検品の基準と通常のレビューの判定が割れたとき。スキルの該当行と3問の矛盾が実害として出たとき。
- 経緯の記録：スライド部品庫 `作業用\研修設計OS_追記文案_条件付き_20261031.md`（反映稿）と、同フォルダの第1稿・第2稿・最終稿の控え。

### DEC-033｜「研修設計OS：試行用の補足」1〜6を研修設計OSの既存の部に入れ、試行で得た判断を部品MD・判断スキル・査読係・CLAUDE.mdに反映する

- 日付：2026-11-06
- 状態：確定（小林さんが変更案を確認し、論点の決定と本文の修正を指示して反映を承認。別コンテキストレビューは別チャットで全文を確認済み。2026-11-06）
- 対象：`grow3-training-design-os.md`（第1部・第2部・第3部・第6部・更新履歴）、`grow3-frameworks.md`（第2部［D］に「問いのデザイン（阻害要因の5分類）」を追加、索引）、`.claude/skills/grow3-judgment/SKILL.md`（「根拠のない創作の禁止」に2行）、`.claude/agents/training-reviewer.md`（冒頭に1行）、`CLAUDE.md`（最上位原則に1行）。リポジトリ外：研修開発 `_package/parts` の GM-01・GM-03
- 決定：
  - 補足1〜3を第2部（7ステップの1と2は往復すると添え、「課題と到達点の置き方」を追加。部品を使うときは選定条件と共通仕様を読む）、補足4を第1部、補足5を第3部、補足6を第6部に入れる。8部構成への組み替えはしない。
  - 補足6の記録先：Decision Logがなければ設計案の中に置く。連続研修では独立したDecision Logを作る（標準成果物セットには加えない）。
  - 阻害要因の5分類は frameworks に項目を足し、OSは参照にする（分類名をOSに書かない）。
  - 第3部に、ゲームの振り返りの接続先は複数ありゴールとインプットにかけられる時間で選ぶこと、ゲーム・ワークの時間は体験の狙いで決めることを追加。第1部の介入の三値の3つ目に、答えにくい問いを全体の場で講師が引き取る例を追加。第6部1問目に、研修の直前に聞いた内容を冒頭で受けるのは先出しではなく接続である旨を追加。
  - GM-01：ゲーム中の時間は知らせないのを既定とする（盛り上がっていて誰も時間を見ていなさそうな場合だけ、残り5分を1回アナウンスする）。§4・§5と、6-1の時間告知の行をこれに合わせる（6-1のほかの行は変えない）。15分の実運用例、所要時間と体験、ルービックキューブ構造の説明、観察項目「誰かが時間を気にしていたか」を追加。差分版の社交ダンスカンパニー（中学校の難しい版）に、講師の実施例を追加。
  - GM-03：§8に刺さりやすい役割（部長役）と、責任が一方に寄らない読みを追加。§10の「Grow3の実施実績がある」を「講師の実施経験あり」とし、具体的な実施記録の参照先は書かない（参照していた実施デッキは未実施の旧版だったため）。
  - 判断スキルに、言い切る前に正本の最新版と全文で確かめること、引用の扱いの2行を追加。査読係に、設計判断の段階では台詞の作り込みを求めない旨を追加。CLAUDE.md に、途中の報告も含めて日本語で書く旨を追加。
  - 更新履歴の適用領域は一般名にし、案件名と先方の内容は書かない。
  - 既存レシピ（RC-01-a・b）の制作物は再生成しない。
- 理由：試行用の補足を、金融機関向け係長研修の設計判断の段階で6版にわたって使い、補足が設計判断に効くことと、補足だけでは決まらない点（記録先、時間の決め方、直前の内容の扱い、答えにくい問いの扱い）があることを確かめたため。試行の中で起きた誤り（参照した既存研修の版と実施の有無の取り違え、外部資料の語の出どころの言い切り、引用の言い換え）を、判断スキルの2行で防ぐ。
- 採用しなかった案：
  - Decision Logを標準成果物セットに加える案（単発の短い研修にも1枚増え、補足6の「新しいテンプレートは作らない」と合わない）。
  - 7ステップの1と2の順序を入れ替える案（既存の設計・採点で使ってきた番号が変わる）。
  - OSに5分類の名前を直接書く案（概念は frameworks 側に置く方針）。
  - GM-01の時間告知を「10分・5分前・1分前」または「残り10分の1回」にそろえる案（どちらも採らず、知らせないを既定にした）。
  - 結果が混ざる前提の台詞を検算する一行（場合分けの台詞を作らない判断にしたため）。
- 見直し条件：実案件で、補足を入れた箇所と既存の7ステップ・5拍の運用が食い違ったとき。時間を知らせない既定で、進行上の支障が出たとき。
- 反映後の確認：`knowledge_build.py build` で研修設計OSは STALE（構造的変化なし）となり照合用の値を再生成。frameworks は STRUCTURAL_CHANGE（見出し1件の追加）となり、小林さんの承認後に `build --approve grow3-frameworks.md` で照合用の値を再生成した。その後の check は ERROR 0件・WARN 0件。
- 経緯の記録：変更案と設計判断案（6版）は grow3-knowledge_workspace の案件作業フォルダ（非公開）。反映前の控えも同じフォルダの `_正本控え_20261106\`。

### DEC-034｜ブログ執筆ルールを、記事を既定の型へ均さず書き手の狙いを損なわずに編集・検品できる形に改める

- 日付：2026-11-09
- 状態：確定（方針は小林さんがチャットで確定。main へのマージは小林さんの承認後）
- 対象：`grow3-blog-writing-context.md`（6・7・9・11・13節）、`.claude/skills/blog-writing/SKILL.md`（本文を左記と一致させる）、`.claude/agents/blog-reviewer.md`、`.claude/skills/grow3-judgment/references/writing-marketing.md`（ブログ採点の段落）、`.claude/skills/grow3-judgment/evals/evals.json`（id 1）、`grow3-marketing-os.md` と `.claude/skills/brand-review/SKILL.md`（表の「ブログ記事」の行）、`導入手順.md`（blog-reviewer の説明）
- 決定：
  - 上位の判断基準は grow3-writing-judgment（A〜I）とし、新しい原則・名前の付いた記事の型・独立したチェックリストは作らない。
  - 言い切りの強さそのものを修正理由にしない。直すのは裏付けのない断定・論理の飛躍・過度な一般化・不当な決めつけ。強い主張は記事全体での支えを見る。
  - 7ステップは必須構成ではなく設計と点検の参考にし、参考観点は固定の採点軸にしない。末尾の問いは義務にしない。本文とCTAは原則分ける。
  - blog-reviewer の5軸固定配点（各20点・100点）を廃止し、記事の狙いを一行で置いてから評価する。採点は求められたときに、記事ごとに軸を宣言して行う。指摘は「出す前に必ず直す・確認する」「提案にとどめる」の2段にする。
  - 「べき」は一律に避けるより、判断の主語・根拠・一般化の範囲が適切かを優先する。体験談は本人が提供・確認した事実に限り、素材にない重要な場面は確認事項にする（未確認を創作と断定しない）。
  - 11節のシーズン別ルールは当該話の執筆時の記録として残し、111話以降には適用しない。
- 理由：AIが記事を既定の型へ均すのではなく、書き手が読者に届けたいものを損なわずに編集・検品できるようにするため。
- 採用しなかった案：新しい原則や記事の型、独立したチェックリストを作る案（既存の判断基準A〜Iと重複し、型への均しを再び生む）。
- 見直し条件：改訂後の記事で、根拠の弱い断定や一般化が公開前に拾えなかったとき。
- 未反映：判断基準の原本（スライド部品庫 `作業用\比較_統合\03_文章の判断基準_初版.md`）の「媒体別のルールとの分担」の修正と、grow3-writing-judgment スキルの差し替えは、小林さんの承認後に行う。
- 追記（2026-11-09）：
  - 残っていた旧ルールを直した：執筆コンテキスト8節の禁止パターン3・4、13節「採点時の補助観点」の導入文（固定の採点軸や追加の減点項目にしない）、13節「★回の基本型」に第5シーズンの型である旨の注記。marketing-os と brand-review の35節「ブログ記事作成時」と36節の更新ルールを執筆コンテキストへの参照にした。evals id 1 の旧軸名に依存した2項目を、問題の性質で判定する文言にした。
  - blog-reviewer の過剰判定を直した：場面に限った解釈と一般法則としての断定を区別し、前者は別の読み方がありうるだけでは必須にしない。実際の出来事として書かれた場面と仮の例を分けて扱う。狙いを果たしている表現にほかの言い方があるだけでは提案しない。
  - E（判断基準の原本と grow3-writing-judgment スキル）は未反映。反映した時点で執筆ルールの移行完了とする。

### DEC-035｜発信の編集思想（面白さ・葛藤の理解・掘り下げ・届け方）を執筆コンテキストの冒頭に置き、正しいが平凡な教訓への収束と過度な事実確認を防ぐ

- 日付：2026-11-09
- 状態：確定（方針は小林さんがブログ111話の検討を踏まえて指示）
- 対象：`grow3-blog-writing-context.md`（0節を新設。6節ステップ4・7節の基本単位・8節の禁止パターン2を最小限調整）、`.claude/skills/blog-writing/SKILL.md`（本文を左記と一致させる）、`.claude/skills/sns-repurpose/SKILL.md`（noteの設計の流れ）、`.claude/agents/blog-reviewer.md`、`CLAUDE.md`（発信の文章を作る作業の節）
- 決定：
  - 読者にとって面白く、考える価値のある発信を最も重視する。面白さは「見え方が豊かになること」とし、逆張りや毎回常識を覆すことは求めない。気づき・行動変容は結果であって到達目標にしない。正しくても面白みに欠ける原稿は、角度の変更・素材の再検討・見送りも選べる（必須の工程や固定基準は作らない）。
  - 読者の悩みは複数の正しさや制約による葛藤として理解する。氷山モデルは思考の道具とし、四層・構造的原因・意外な結論を義務にしない。
  - 共通の思想と媒体の設計を分ける。ブログは中心の論点を選び、論点の数は機械的に制限しない。noteは網羅も選べ、固定の流れ（場面→構造→問い）をやめる。SNS・ポッドキャスト・制度解説にはブログの読み物設計を一律に当てはめない。Threads と CTA の設計は変えない。
  - blog-reviewer は、読み手としての所見を本文に即して述べ、「正しいがありきたり」（編集上の提案）と「根拠を超えた断定」（事実・根拠・一般化の問題）を区別する。既存の2段の重さと採点の方式は維持する。
  - AIは探索では仮説・架空の事例で自由に考え、執筆では仮説を事実にせず、架空の例を実話と誤認させず、守秘に配慮する。指摘には対象を直し、反対の極の一律ルールを作らない。
  - 判断基準A〜Iと重なる点（言い切りと余地の両立、仮説の扱い、個人の責任）は再登録せず、0節から参照する。
- 理由：ブログ111話の検討で、AIが文章を正しいが平凡な教訓へ収束させたり、書き手の発想を過度な事実確認で止めたりする問題が明らかになったため。
- 採用しなかった案：面白さを固定構成や採点項目にする案、ボツ判定の必須工程を設ける案、判断基準A〜Iを別の表現で再掲する案。
- 見直し条件：改訂後の記事で、面白さを理由に根拠のない断定や一般化が通ったとき。

### DEC-036｜抽象的な文の点検（文章の判断基準Iの適用）を blog-reviewer と執筆コンテキストに置く

- 日付：2026-11-09
- 状態：確定（小林さんがチャットで指示）
- 対象：`.claude/agents/blog-reviewer.md`、`grow3-blog-writing-context.md`（7節「基本単位」）、`.claude/skills/blog-writing/SKILL.md`（本文を左記と一致させる）
- 決定：blog-reviewer の「出す前に必ず直す・確認する」の対象に「誰が何をする話か読み取れない文」を加え、「抽象的な文の点検」の小節を足す。判定は3つに分ける：その文と前後を読んでも誰の、どの行動が、どう変わる話か分からない文は必須（同じ場面の人と行動で書き直した文例を付ける）／意味は分かるが直前の説明を繰り返しているだけの文は提案（削除も選択肢）／具体例から新しい関係や意味を引き出す文は抽象的でも指摘しない。あわせて、書き手が書きながら気づけるように、同じ確かめ方を執筆コンテキスト7節「基本単位」に一項加える。
- 理由：判断基準A〜Iはリポジトリになく blog-reviewer から参照できないため、111話の下書きで「誰が何をする話か読み取れない文」がレビューを通過した。新しいルールを増やさず、既存の基準Iをレビューで実際に使われる場所に置く。

### DEC-037｜研修設計OSに「商品としての研修の設計（商品設計の原則）」を追加し、設計の関門（着手票・照合）を置く

- 日付：2026-11-15
- 状態：確定（差分案を小林さんが採否つきで承認）
- 対象：`grow3-training-design-os.md`（第1部末尾に商品設計の原則の節、第4部冒頭に注記）、`.claude/skills/training-design/SKILL.md`（発火条件と設計の関門の手順）、`.claude/skills/grow3-judgment/references/examples.md`（事例12・13）、`scripts/design_gate_check.py`・`scripts/design-gate-active.txt`・`scripts/stop-hook-check.sh`・`.claude/settings.json`（関門の道具とフック）、`CLAUDE.md`（最上位原則に関門の1行）、`導入手順.md`（設計の関門の節）
- 決定：
  - 第1部末尾に商品設計の原則を追加：商品コンセプト（経営者がお金を払う理由＝研修で会社の何が見えるようになるか）・学習ゴール・成果物を混ぜない／入口商品は全工程を担わない／螺旋的成長は固定の受講順序ではない／訴求とゴールは切り分けてよいが、学習ゴール・成果物にない機能を払う理由に付け足さない／対外の言葉は顧客の事実描写。
  - 「ゲーム・体験と学びは一対一ではない」は商品設計の節ではなく、第4部（テーマ別マッピング）冒頭の注記として置く（小林さんの判断）。
  - 設計の関門：設計の仕事は作業フォルダに着手票（今回の仕事／適用する既存判断の原文引用／今回の判断基準）を書いてから始め、納品時に照合を添える。機械チェックは `design_gate_check.py`（AI非依存）。検査対象は `grow3-knowledge_workspace\drafts` 配下＋extra登録。extra:（drafts外の作業フォルダの絶対パス）は公開の `design-gate-active.txt` ではなく、git管理しない `scripts/design-gate-local.txt` に `--init` が登録する（公開リポジトリに作業フォルダの絶対パスを載せない）。書き込み前（PreToolUse）と停止時（Stop）のフックで遮断する。
  - 強制できていない経路を仕組みの一部として明記する：Claude Code以外のAI、Bash経由の書き込み（書き込み前のみ。停止時は検知）、納品時の照合の自動強制、python不在の環境、drafts直下の単独ファイル。完成した仕組みとして扱わない。
- 理由：商品設計の原則が設計経路の上（公開OS・スキル・フック）から読めず・効かず、設計のたびに同じ説明が必要だったため。内輪の判断は公開リポジトリに書かず、Dropbox側の方針・共通仕様に置く。
- 採用しなかった案：新しい独立資料（地図・別OS）を作る案、判断の良し悪しを機械で自動判定する案、検品用AIを増やす案、登録簿に載ったフォルダだけを見る方式（素通りが実測されたため、drafts配下の自動検出へ変更）。
- 見直し条件：関門が設計以外の作業を誤って止めることが続いたとき、または未強制の経路（他AI・照合）からの納品事故が起きたとき。
- 追記（2026-11-29。小林さんの判断。試行）：着手票と照合の運用は残し、フックによる機械的な強制停止（書き込み前の PreToolUse と、停止時の Stop の中の検査）を外す。期間は 2026-12-06 の再検討まで。元に戻せる形にしてある（戻し方は `.claude/settings.json` の注記と `scripts/stop-hook-check.sh` の `GATE_ENFORCE`）。`design_gate_check.py` と設定ファイルは変えていない（手で流す検査はそのまま使える）。
  - きっかけ：2026-11-15〜11-29 にフックが止めた36件のうち、票の無い設計の仕事を止めたものは0件、作業フォルダがリポジトリ直下でなく、スクリプトが見つからずにフックがエラーになったものが33件（うち29件は毎朝の自動収集の判定役の書き込み。11/21まで。自動収集は11/29時点で動いており、反映待ちは0件）、設計ではないフォルダの誤検出が2件、試験が1件。同じ期間に着手票26枚・照合26枚が書かれている。
  - 位置づけ（小林さんの注意）：33件の不具合は「期間中ずっと関門が働いていなかった」ことを意味しない。着手票に予防の効果があった可能性は否定できない。効果が無かったと決めたのではなく、外して実際にどうなるかを見る。
  - 数字の読み方：止めた回数は数えられるが、先に票を書かせた回数は数えられない。
  - 12/6に見ること：強制を外したあとも、設計の仕事の前に着手票が書かれ、納品時に照合が添えられたか。小林さんが同じ説明を繰り返すことが増えたか。12/6までに設計の仕事が無ければ「機会が無かった」と書き、問題が無かったとは読まない。
- 追記（2026-12-07。小林さんの判断）：機械的な強制を外した試行は、2つの研修案件（D社・E社）の経験学習の実証に限って続け、2027-01-29 に有効性を判断する。着手票を書くこと自体は実証の条件にせず、既存の判断基準の参照・重要な設計判断・見直す条件が構想案などに残っていれば同じに扱う。
  - ほかの案件の扱い（案ア）：今のまま止めない。ほかの案件の結果は、1/29 の判定には混ぜない。ただし、手戻りや取りこぼしがあれば、別に記録は残す。この一行は、1/29 に試行の扱いが決まったら役目を終える。

### DEC-038｜研修設計OSに個人と組織の相互循環と「目的・目標・訴求の整合」を統合

- 日付：2026-11-22
- 状態：確定（差分案を小林さんが(3)の構造修正つきで承認）
- 対象：`grow3-training-design-os.md`（第1部・第2部・第6部への追記。既存文の削除なし）
- 決定：
  - 第1部「研修の定義・目的・最終目的」に「個人と組織の関係」を追加：個人と組織を上下関係で捉えない。一人ひとりの力の発揮→組織の成果→個人の成長・新しい目的、の相互循環を設計の前提に置く。
  - 商品設計の原則に追加：訴求で経営成果を前面に出しても設計思想は変えない。個人の成長を組織成果と切り離して裏に隠さない。因果（一人ひとりの変化→組織の成果）を示すことは、全体像の先出しではなく独自性の訴求になる。
  - 第2部に「目的・目標・訴求の整合」を追加：訴求と研修目的は上下関係ではなく、事業コンセプト・設計思想から展開する別の軸（当初案は訴求を目的の上位に置いており、小林さんが並列構造に修正）。文言修正は上から整合を確かめ、どの位置づけを直すのか明示し、修正後に全体整合を再評価する。
  - 第6部の3問の適用範囲に、研修の目的・目標・メニュー・案内文など参加者が冒頭で読む文言を含めた。
- 理由：RC-01入口商品の目的・目標の置き直しで、(a)マーケティングの定型（経営者向けだから個人の成長を後ろに）に引かれた助言、(b)目標への体験の結論の書き込み（答えバレ）、(c)指摘箇所だけの部分修正、が起きた。ルールが足りなかったのではなく、既存原則（発見の所有権・商品設計の原則・第6部の3問）が目的・目標・訴求の文言と修正手順に使われていなかったため、新規原則は相互循環の1項目にとどめ、残りは適用範囲の明示とした。
- 採用しなかった案：新しいMD（原則集・レビュー基準）を増やす案／訴求の因果文を削る案（因果を示すことは小林さんの確定判断。宛先の区別＝買い手向けは因果を示してよい・参加者が冒頭で読む文言には結論を書き込まない、で両立）。
- 見直し条件：この追記後も、訴求の都合で設計思想を変える助言や、目標への結論の書き込みがレビューを通過したとき（そのときは第6部の3問の運用を見直す）。部分最適を防ぐルール自体が部分最適になっていないかの点検を、OS改訂時の確認に含める。

### DEC-039｜研修設計OS第2部の設計の順序の行に、「ゴールから設計すること」と「発見を決めること」の区別を置く

- 日付：2026-11-29
- 状態：確定（小林さんが文面を見て承認）
- 対象：`grow3-training-design-os.md`（第2部 ADDIE の設計の行に1文を追加。既存文の削除なし）、`.claude/skills/training-design/SKILL.md`（実行手順4の末尾に、正本第2部への案内を1行）
- 決定：設計の行「ゴール（行動）→構造→ワーク→時間 の順で決める。」の後ろに、「ゴールから設計することと、参加者が何を発見するかを決めることは区別する（第1部「何を発見するかは固定しない」参照）。」を足す。スキルには文を写さず、案内だけを置く。
- 理由：2026-11-29 の2案件の構想で、「ゴールから順に決める」に従ううちに、参加者が何を発見するかまで先に決めた案になった。第1部の原則（何を発見するかは固定しない）は既にあるが、設計の順序を読んでいる場所からは目に入らなかった。新しい原則は足さず、既存の原則への参照を、順序を定めた行に置く。
- 採用しなかった案：7ステップの各行にも同じ文を置く案（同じ文を複数の場所に持たない）。
- 見直し条件：この追記後も、順序に従う中で発見の中身を先に決めた設計案が出たとき。

### DEC-040｜研修設計OS第1部の「講義より対話」を「講義と対話・体験の組み合わせ」に書き直し、ワーク比率を合否の基準から外す

- 日付：2026-12-06
- 状態：確定（小林さんが文案を示して指示。文案との違いは下の「文案からの変更」の2点。最終の文面は 2026-12-06 に小林さんが確認し、確定。「追加した文や運用メモへの移動にも違和感はありません」）
- 対象：`grow3-training-design-os.md`（第1部「設計哲学」の1項。運用メモの項名。更新履歴）、`.claude/agents/training-reviewer.md`（Step 3 の4番）、`.claude/skills/coaching-training/SKILL.md`（採点前の原則に1項、軸1の診断の問い・信号の表・配点、3軸の見出し）、`.claude/skills/coaching-training/evals/evals.json`（合格条件の文言）、`.claude/skills/grow3-judgment/references/training-review.md`（時間圧縮の設計の1文）、`~\.claude\agents\training-reviewer.md`（リポジトリ側と同文の写し。Git の外）
- 決定：
  - 正本の項（全文）：「講義と対話・体験の組み合わせ：参加者が新しい知識や視点を得て、自分の経験や判断の前提を捉え直し、試行・対話・内省を通じて認識や判断を深め、その後の行動につなげられるように設計する。講義・対話・体験は、時間を奪い合う関係ではなく、互いの価値を高める関係として組み合わせる。講義や理論は、新しい視点を提供し、体験を意味づけ、違和感を言葉にし、学びを他の場面にも活用できるようにする重要な材料である。一方で、インプットが多すぎて参加者自身が考える機会が失われないようにする。ワークや対話・内省の時間を全体の半分程度以上とるのは設計上の目安で、合否の基準にはせず、テーマ・対象者・目的・顧客の要望に応じて調整する。研修後の実務で学習の循環が始まることにも価値を置く。」
  - 係とスキルは、この目安の数字を持たず、この項を参照する（運用メモに記載。小林さんの同日の先の指示「正本の1か所に置いて、係とスキルはそこを参照する形にして」）。
  - もとの文「講義より対話：ワーク比率の目安は約半分以上（〜55%）。座学は最小限。」は置き換えた。「座学は最小限」は戻さなくてよい（小林さん、2026-12-06）。
  - 係（training-reviewer）の「基準（55%以上）を満たすか」と、採点スキル（coaching-training）の比率の信号（55:45〜60:40／65:35以上）・目標値（50%〜55%以上）・配点の比率の句（50%以上／40%台／40%を切る）を外し、正本のこの項を参照する形にした。
  - 採点スキルの信号（黄色・赤）と配点の数字は、詳しく見るための目印であり、減点や合否の条件ではない、と採点前の原則に置いた。軸1の配点は、状態（参加者が受け身のまま続く長い講義があるか、考える・試す・対話する・振り返る機会があるか）を先に書き、講義の連続時間（15分・20分）は目印として添える形にした。軸1の信号の表に「何に気づくための目印か」の列を足した。
  - 時間を空けるときの「圧縮は必ず2〜3章にまたがって設計する」（採点スキルの打ち手1、判断スキルの参照、係）を、「削ることで参加者のどの経験・気づき・対話・振り返りが失われるかを先に確かめ、失われる価値が小さい所から削る」に改めた（小林さんの同日の指示「一律の手段の指定を外し、削ることで失われる価値から判断する形に」）。実績の数字（単一章で5〜10分、横断で30分規模）は、参考として残した。採点スキルに置き、係と判断スキルの参照はそこを指す。
- 文案からの変更（小林さんの文案に対して）：①「講義・対話・体験は、時間を奪い合う関係ではなく、互いの価値を高める関係として組み合わせる。」の1文を足した（同じ指示の中の小林さんの言葉）。②講義や理論の価値に「違和感を言葉にし」を足した（同上）。
- 理由：同じ基準が、係「55%以上」・正本「約半分以上（〜55%）」・スキル「50%以上」の3通りに書かれ、目安が合否の線として読まれていた（2026-12-06 の外部診断で判明）。小林さんの言葉（2026-12-06。この項を最初に改めたときの指示）：「ワーク比率の数字はおおよその感覚。」「合否の線にはせず、この意図に照らして判断できる記述に改め、正本の1か所に置いて、係とスキルはそこを参照する形にして。」「見たいのは学習の質で、参加者がどんな経験をし、何に気づき、認識や判断がどう変わり、その後の行動につながるか。」同日の次の指示：講義や理論にも、新しい視点を渡す・体験を意味づける・違和感を言葉にする・学びを別の場面に使えるようにする価値があり、講義・対話・体験は時間を奪い合う関係ではない。
- 採用しなかった案：比率の数字を1つにそろえて合否の線として残す案（数字は目安であり、線ではない）。時間の比率を回数など別の数え方に置き換える案（小林さん、同日の最初の指示「時間を回数に置き換えたいわけではない」）。数字を消す案（「数字をなくすのが目的ではない」。目安として正本の1か所に残した）。「インプットが多すぎる問題を避ける」から書き出す案（同日の途中の文面。講義と対話を対立として書くことになるため、書き直した）。
- 残した課題：採点スキルの軸1の名前「座学偏重」、軸2・軸3の信号の目的の列、「最も点が伸びる改善」の言い方は、今回は変えていない（構造の見直しの改訂候補に入れた）。claude.ai 側の coaching-training は古い版のままで、比率の数字が残る。
- 反映後の確認：`python scripts/knowledge_build.py build` を実行（ERROR 0／WARN 0。本文だけの変更で、構造の変化なし）。採点スキルの検証条件（evals）を、書き換えた合格条件で1回流した（記録は `.claude/skills/coaching-training/evals/runs/`）。
- 見直し条件：この項を参照した係・スキルの査読で、時間比率や講義の連続時間の数字が、再び合否や減点の条件として使われたとき。または、目安が無いことで、インプットに偏った設計が査読を通ったとき。

---

### DEC-041｜毎回載る指示書と判断スキルを、目的・役割・守る線を中心に組み替える（束1）。DEC-022 を「考えることはどのAIも担う」に改める

- 日付：2026-12-06
- 状態：確定（小林さんが設計案を読み、修正を示したうえで「上記の修正を反映したうえで、束1を適用して構いません」と承認。DEC-022 の変更は「承認します。考えることはどのAIも担い、それぞれの異なる視点や能力を活かしてください。」）
- 対象：全体の指示書（`~\.claude\CLAUDE.md`。Git外）、`CLAUDE.md`、`.claude/skills/grow3-judgment/SKILL.md`、記憶メモの索引（Git外）、Dropbox 直下の指示書（Git外。Structure の節を1行に）
- 決定：
  - 全体の指示書の冒頭に「何のためのチームか」を置く。文はAIが書いた（小林さん「これまで共有した考え方をもとに、AI側で文章にして構いません」）。目的の共有であり、毎回の確認項目や行動の義務ではない、と続けて書いた。
  - 「お客さんへの支援の基準を、このチームにも当てる」の節を置く（研修設計OS 第1部、支援OS 原則1・2、第5部の4点セット）。必要な場面で使う考え方であり、毎回の手順ではない。
  - 聞く範囲は、全体の指示書の1か所で決める。安全に関わる線（正本の変更・対外に出すこと・金額・認証・取り消せない操作）は実行の前に承認を得る（status が draft の正本も含む）。整合を取るだけの修正と明らかな誤りは、その場で直してよい（小林さん 2026-12-06 の先の指示「明らかな誤りの修正に承認は要らない」。全体の指示書に入れたので、定時の自動実行を含むすべての仕事に載る）。探索と、変更案・候補づくりは自由に進める。「新規設計」「高単価」というだけでは、着手前の承認を求めない。判断スキルの事前ゲートと「質問と仮定の切り分け」を、同じ向きにそろえた。
  - 「同一論点の訂正が2回発生したら切り替える」を、回数で決めず、試行錯誤で何が失われ何が生まれたかを見る形に替えた。
  - 「GPT／Claudeの役割境界」「Claudeの内部フェーズ」の2節を「AIどうしの協働」の1節にした。考えることはどのAIも担い、それぞれの異なる視点や能力を活かす。フェーズ名（LOAD CONTEXT → …）と「記事を書く作業では、この分担を適用しない」の文は無くなった。他AIの案を受けたときに確かめる5項目は残した。他AIの文章でも、小林さんが訂正せずに共有したものは、小林さんが納得して共有した考えとして扱う。
  - 報告の形（終わったことの一行と置いた場所。小林さんにしか決められないことがあるときは先頭に）、スライド部品庫の節（細目は README に従う、の案内に短く）、「学習の還流」→「決まりの足し方と外し方」。
- 設計案から外したもの（小林さんの修正、2026-12-06。原文は `drafts\事業設計仮説\小林さんの返事_20261206_束1への修正.md`）：「仕事を返す前に確かめる…」の3つの自己確認／「新規設計・高単価」での着手前の承認／「迷うときは見せる側に倒す」「迷うときは仕上げる側として扱う」／回数の基準／「違う前提の読み手を一つ入れる」「仮説を一つ置く」の義務の書き方／「読み」の「仮説」への一律の置き換え。
- 変えていないもの：owner-reviewer に通す対象と、最終判断は小林さん。最上位原則の全文。着手票と関門。追記待ち。正本OSの更新の手順。「新規クライアントへの初回提案、高単価案件、既存商品と異なる新規設計は、確定前に別コンテキストレビューを1回通す」（着手前の承認ではなく、レビューの決まり）。モデルの配分。
- 理由：どの仕事にも届く層（全体の指示書）が手順と確認でできていて、目的と良い判断が届きにくい層にあった（設計 `drafts\事業設計仮説\設計_20261206_ClaudeCode_構造と協働の設計.md` 1章）。
- 反映後の確認：適用後の差分を owner-reviewer に1回通し、安全の線の書き方（変更案・候補づくりは自由、実行の前に承認。語は小林さんの言葉どおり「正本の変更」）、義務に読める言い回し3か所、「見立て」の戻しを直した。全体の指示書は定時の自動実行にも載る。自動実行の出力が変わっていないかは、翌朝に1回見る（この時点では未確認）。
- 戻し方：リポジトリはこのコミットを戻す。Git外の3本は、控え（`drafts\事業設計仮説\控え_束1_20261206\`）から戻す。戻すかどうかを決めるのは小林さん。回数では決めず、起きたこと（何が失われ、何が生まれたか）を原文で出して判断する。守る線に関わる事故、または自動実行の出力の変化が見えたときは、すぐ出す。
- 見直す時：遅くとも 2027-01-29（探究記録で、正本・係の定義の見直しを置いてある日）。
- 残した課題：`CLAUDE.md` の「作業は、直近の案件で要るもの、または次の案件で実際に困るものに絞る。どちらでもない作業は、提案だけにして実行しない。」は、小林さんの 12/6 の言葉（「次の研修や実案件を待たず、今ある材料で試して構いません」）と向きが違う、と owner-reviewer が指摘した。既存の判断基準の変更にあたるので、今回は変えず、小林さんに確かめる。`logs/search-friction.yaml` の冒頭の注記に「VALIDATEフェーズ」の語が残っている（ほかのセッションの未コミットの変更があるファイルなので、触っていない）。

---

### DEC-042｜人事制度設計のスキルを案内の型にし、係と採点スキルの「賛同から入らず」「最も点が伸びる改善」をそろえる（束2の一部）。チャットへ渡す一式を作るスクリプトを置く（束3）

- 日付：2026-12-06
- 状態：確定（小林さん 2026-12-06「束2・束3についても、既存の設計を活かして具体的な改訂を進めてください。」設計は `drafts\事業設計仮説\設計_20261206_ClaudeCode_構造と協働の設計.md` の4章・5-2・6-2）
- 対象：`.claude/skills/hr-system-design/SKILL.md`、`.claude/agents/blog-reviewer.md`・`sns-draft-reviewer.md`・`training-reviewer.md`（全体の側 `~\.claude\agents\training-reviewer.md` も同じ文に）、`.claude/skills/coaching-training/SKILL.md` と evals、`.claude/skills/grow3-judgment/references/training-review.md`、`scripts/build_chat_skills.py`（新規）
- 決定：
  - 人事制度設計のスキルは、正本（`grow3-hr-system-design-os.md`）と同文の写し（268行）をやめ、正本の場所・どの仕事でも読む所・仕事ごとに読む部・手順だけを書く（約40行）。正本の本文は1か所になる。賃金の仕事では、マーケティングOS 37節と MQ会計もあわせて読む、と案内した。
  - 「賛同から入らず」（ブログの査読、SNSの検品、研修の査読、採点スキル）を、owner-reviewer と同じ向きの「根拠のない肯定はしない。問題点から入ることも、賛同から入ることも、型にしない。」にそろえた。
  - 「最も点が伸びる改善1つ」を「参加者の学習にとって最も効く改善1つ（点数の伸びは、その目印）」に替えた（小林さん 2026-12-06「点数は評価の手段として残してよいが、点数を上げること自体を目的にしない。」）。採点スキルの検証条件の文も同じ意味に合わせた。
  - チャット（claude.ai）へ渡す一式は、手で書き分けず `scripts/build_chat_skills.py` で作る。中身はコミット済みの版から取り、正本の写しを references に入れ、1行目に正本の名前・写した日・ハッシュを書く。`--check` で、一式が正本より古いかが分かる。対象は grow3-judgment、coaching-training、sns-repurpose、hr-system-design。
- 今回やっていないこと：ブランドのスキルと発信のスキルを案内の型にすること（ブランドは、チャットのプロジェクトの資料で写しが使われていないかを小林さんに確かめてから。発信は、ほかのセッションの未コミットの変更が終わってから）。全体の側の係の定義2本（法令の事実確認、研修の査読）を外すこと（係の定義の削除なので、小林さんに確かめてから）。正本OSの本文の変更（人事制度設計OSの相場比など。候補のまま）。SNSの検品の「10件程度」は、目安として読める書き方なので変えていない。
- 戻し方：このコミットを戻す。全体の側の研修の査読は、リポジトリの側から写す。
- 見直す時：人事制度の仕事で、正本を読まずに一般論で書かれた成果物が出たとき（案内の型の副作用）。

---

### DEC-043｜人事制度設計OSの相場比を目安に戻し、利益5要素を読み方の記録にする。作業の価値の見方を広げ、ブランドのスキルを案内の型にする

- 日付：2026-12-06
- 状態：確定（小林さん 2026-12-06。原文は `drafts\事業設計仮説\小林さんの返事_20261206_正本反映と今後.md`）
- 対象：`grow3-hr-system-design-os.md`、`grow3-marketing-os.md`、`CLAUDE.md`、`.claude/skills/brand-review/SKILL.md`、`scripts/build_chat_skills.py`、Git外の `~\.claude\agents\training-reviewer.md`
- 決定：
  - 人事制度設計OS 第5部：相場の8〜12割を、Gate4 の通過条件から、相場から離れた等級に気づくための目安に戻した。相場との差は事業モデルとセットで読み、離れる等級があれば、粗利・お客さんに提供している価値・働く人に返っている価値のどこで支えるかを経営者に尋ねる。答えが出ないことは、止める理由ではなく、Gate1 と経営の見立てに戻る合図とする（小林さん「1-①、1-②、1-③の3つを承認します。」文面は `drafts\事業設計仮説\候補_20261206_ClaudeCode_顧客に返す価値から見る改訂候補.md` の候補1-①）。
  - 同「利益5要素（未確認）」を「利益5要素（読み方の記録）」にし、記載時の意図（確定していない）と、現在確かめられる構造（`grow3-frameworks.md` のMQ会計の項「利益を動かす5要素：P・V・Q・F・G」）を分けて書いた（小林さん「当時の記載意図と、現在確認できるMQ会計の構造を区別してください。」「私自身も記載した当時の意図を覚えていません。MQ会計の4大要素P・V・Q・FにG（利益）を加えたものを指している可能性が高いと思います。過去の記載意図を無理に確定する必要はありません。」）。
  - マーケティングOS 37節の末尾に、人事制度設計OS 第5部への案内を1行足した（候補1-③）。
  - リポジトリの指示書の「作業は、直近の案件で要るもの、または次の案件で実際に困るものに絞る。どちらでもない作業は、提案だけにして実行しない。」を、作業の価値を直近の必要だけで決めず、顧客に返す価値・既存の資産・新しい可能性・先の仕事への効き方も見る形に書き直した。仕組みを整えることや資料を増やすこと自体は目的にしない（小林さん「例外として加えるのではなく、元の指示自体を見直してください。」）。依頼の範囲の外を善意で変えない歯止めは、同じ指示書の最上位原則が担う。
  - 全体の側の係の定義のうち、`training-reviewer` はリポジトリの側と同文で、リポジトリの外での使用はテスト1回だけだったので外した（控えは `drafts\事業設計仮説\控え_束1_20261206\全体の側_training-reviewer_backup_20261206.md`）。`legal-fact-checker` は、リポジトリの外の仕事で2回使われ、チャット側の legal-update-watch の委任先でもあるので残した（小林さん「リポジトリ外の仕事への影響を確かめたうえで、重複している定義を外して構いません。」）。DEC-042 の戻し方にある「全体の側の研修の査読は、リポジトリの側から写す」は、これで要らなくなった。
  - ブランドのスキル（brand-review）を、正本 `grow3-marketing-os.md` と同文の写し（1,261行）から、案内の型（正本の場所・どの仕事でも読む所・仕事ごとに読む部・手順）にした。チャットで読めなくならないよう、`scripts/build_chat_skills.py` の対応表に足し、渡す一式の references に正本の写しが入るようにした。チャット（claude.ai）に登録済みのスキルには、brand-review と blog-writing は無い（2026-12-06 に確認）。チャットのプロジェクトの資料での利用は、ここからは確かめられない。
- 今回やっていないこと：発信のスキル（blog-writing）を案内の型にすること。スキルと正本 `grow3-blog-writing-context.md` に、別のセッションの未コミットの変更があるため、本文の案だけを `drafts\事業設計仮説\案_20261206_発信スキルの案内の型.md` に置いた。
- 反映後の確認：差分とブランドのスキルを owner-reviewer に1回通した。利益5要素の出どころ（frameworks の項と小林さんの言葉）を本文に書く、当時の記載がMQ会計との接続に触れていたことを残す、相場比の段落を3つに分ける、ブランドのスキルの「どの仕事でも読む所」に5節の®の言い方・帰属の表記・価格と開発中の扱いを足す、を当てた。
- 承認された候補1-①の文面との違い：段落を3つに分けた。「相場の8〜12割は、」のあとに「相場から離れた等級に気づくための」の句を足した（owner-reviewer の指摘。何のための目安かを先に言うため）。ほかの文は、承認された文面のまま。
- 小林さんの判断に残したこと：①上の句を足したままでよいか ②相場より低い水準を問う所に、最低賃金など法令の下限の確認を先に行う一言を足すか（owner-reviewer の指摘。足していない）③経営者への問い「…のどこで支えるか」が、3つから選ぶ形に読めるという指摘（承認済みの文面なので、変えていない）。
- 古い行と同じ趣旨の文が、判断スキル・係の定義・全体の指示書・記憶メモに残っていないことを確かめた（残っていない）。
- 戻し方：このコミットを戻す。全体の側の研修の査読は、控えから戻す。
- 見直す時：作業の価値の1行は、「先の仕事に効く」を理由に、依頼の範囲の外の資料や仕組みが増えたとき。ブランドのスキルは、正本を読まずに一般論で書かれた文章が出たとき。

---

### DEC-044｜相場比の文を、選ぶ問いから関係と循環を見る問いに直し、法令の最低ラインと相場の違いを書く。発信のスキルを案内の型にする（構造の改訂の一区切り）

- 日付：2026-12-06
- 状態：確定（小林さん 2026-12-06。原文は `drafts\事業設計仮説\小林さんの返事_20261206_相場比と一区切り.md`）
- 対象：`grow3-hr-system-design-os.md` 第5部「外部相場との整合」、`.claude/skills/grow3-judgment/references/sr-work.md`、`.claude/skills/blog-writing/SKILL.md`、`scripts/build_chat_skills.py`
- 決定：
  - DEC-043 で足した句「相場から離れた等級に気づくための」と段落の分け方は、そのまま（小林さん「そのままで構いません。」）。
  - 法令上の最低ライン（最低賃金など）は、相場とは性質が違うことを1か所に書いた。相場は事業と合わせて読む目安、法令の最低ラインは事業の事情にかかわらず割ってはいけない線で、その時点の一次情報で相場とは別に確かめる。数値は正本に書かない。範囲給の下限とは別の語として書き分けた（小林さん「法令上の下限と外部相場は性質が異なります。既存の法令確認の仕組みとの関係を確認し、必要であればその違いが分かる一言を加えてください。」）。既存の仕組みとの関係：人事制度設計OSには、最低賃金・法令の下限への言及が無かった。法定の数値を根拠なしに断定しない決まりは判断スキルの `references/sr-work.md` に、一次情報で確かめる係は legal-fact-checker にある。`sr-work.md` の制度数値の例に「最低賃金」の語を足した（整合の修正）。
  - 経営者への問いを、「粗利・お客さんに提供している価値・働く人に返っている価値のどこで支えるか」から、三つのつながりを見る問い（「…つながるなかで、支えられていますか」「つながりが弱いのは、どこだと感じますか」）に直した。顧客への貢献から粗利が生まれ、給与や働く環境として働く人に返り、さらに顧客に提供する価値を高めていく循環がありうる、という文を、マーケティングOS 37節「経営数値と人事の一気通貫モデル」につないで置いた（小林さん「いずれかを選ぶのではなく、それぞれの関係や循環を考えるという趣旨です。」「既存のマーケティングOSの考え方と接続して表現してください。」）。
  - 「給与の低さを、仕事の意味や居場所で正当化することはしない。同時に、働く人が得る価値は給与だけではないとも考える」を、対等な2文で置いた（小林さん「給与の低さを仕事の意味や居場所で正当化する意図はありません。一方で、働く人が得る価値は給与だけではないとも考えています。」）。あわせて、承認済みの文面にあった「競り負ける分を、何で補うのかを問う」を「競り負けるおそれに、どう向き合うのかを問う」にした（「補う」が、給与以外の価値を低い給与の穴埋めとして読ませる、という owner-reviewer の指摘。小林さんの上の言葉に合わせた直し）。
  - 発信のスキル（blog-writing）を、正本2本の写し（880行）から、案内の型にした。直前のスキルにあった未コミットの変更は、正本 `grow3-blog-writing-context.md` の未コミットの変更と同じ中身の写しだったので、失われるものはない（控えは `drafts\事業設計仮説\控え_束1_20261206\blog-writing_SKILL_backup_20261206.md`）。正本の側の未コミットの変更には触れていない。`scripts/build_chat_skills.py` の対応表に足した。
- 反映後の確認：差分と発信のスキルを owner-reviewer に1回通した。「下限」の語が範囲給の下限と重なる、正本の本文にスキルのパスを書かない、2文の重さをそろえる、問いを口に出せる言葉にする、発信のスキルに経営数値の記事の行と、シーズン別ルールは110話までという断りを足す、を当てた。
- 発信のスキルは、コミット済みの正本にある見出しだけを指す（作業中の正本にだけある見出しは、名前で指さない。チャットへ渡す一式はコミット済みの版から作るため）。このスキルの写しを前提にした係・道具が無いことを確かめた（係とほかのスキルは、正本 `grow3-blog-writing-context.md` を直接指している）。
- 自動実行への影響（束1の全体の指示書の変更について）：語彙収集と同じ呼び方・同じフォルダで `claude -p` を1回試し、JSONだけが返ること、ログイン枠で動くことを確かめた。語彙収集（次は 12/07 4:00）と研究ダイジェスト（次は 12/13 5:30）の本番の実行は、この時点では未確認。どちらの道具も、応答がJSONとして読めなければ自分でエラーにする作りになっている。研究ダイジェストはAPIキーの経路で、試していない。観測ハブにも Claude を呼ぶ道具（aivendor・legal_runner・podcast）があり、これらの本番の実行も未確認。
- 経営コックピット：小林さんの判断「既存の道具の設計思想を活かしたいので、新しい道具の開発を先行させず、今回得られた仮説を発展材料として残してください。」により、候補1-④の1枚は作り進めない。仮説は `drafts\事業設計仮説\試行_20261206_思考特性の違うAIの協働\` の 06〜09 に残す。
- 一区切り：DEC-041〜044 で、ハーネスの構造の改訂（毎回載る指示書、判断スキル、係、スキルの案内の型、チャットへ渡す一式）を一区切りとする（小林さん「今回のハーネスの構造的な改訂は一区切りにしましょう。今後は実際の仕事を通じて、改善された環境で互いの能力を活かしていきたいと思います。」）。未承認のまま残っているもの：`候補_20261206_ClaudeCode_顧客に返す価値から見る改訂候補.md` の候補2・3と「発展」、`候補_20261206_ClaudeCode_構造から見る改訂候補.md` の残り。
- 戻し方：このコミットを戻す。
- 見直す時：遅くとも 2027-01-29（DEC-041 と同じ日）。案内の型のスキルは、正本を読まずに一般論で書かれた成果物が出たとき。

---

### DEC-045｜チームの目的の文を、小林さんが書いた文に差し替え、Claude Code・Claudeチャット・ほかのAIで共通にする

- 日付：2026-12-06
- 状態：確定（小林さん 2026-12-06「全体の指示書も、同じ文に差し替えてください。」）
- 対象：Git外の `~\.claude\CLAUDE.md` の「何のためのチームか」、チャットの個人設定に貼る文（`drafts\事業設計仮説\チャット側への反映_20261206_操作と文案.md`）
- 決定：
  - 目的の文（小林さんが書いた原文。言い換えない）：
    > 人とAIがそれぞれの知識・経験・能力・視点を活かし、一人では生み出せなかった価値を生み出す。
    >
    > 任せられることで考える余白が生まれ、一緒に考えることがおもしろくなり、仮説を持って試すことで互いに育っていく。その成長を、お客さんに届ける価値にもつなげていく。
    >
    > 限られた認知資源を何に使い、何に仮説を持つかも大切にする。
    >
    > これは目的の共有であり、毎回の確認項目や行動の義務ではない。
  - DEC-041 でAIが書いた文（「小林さんが、考えたいことに時間を使える。…」）は、この文に替えた。
  - 目的は共通にし、役割や仕事の進め方は、それぞれの能力・特性・環境に応じて変えてよい（小林さん「目的を共有することと、行動を統一することは別です。」「今回の目的の文は、今後ほかのAIと協働する際にも共有できるものとして考えています。」）。ほかのAIに渡すときも、上の原文をそのまま渡す。
  - 全体の指示書では、目的の文のあとに、共通の文であることの注記を1つと、DEC-041 からある「新しい視点に価値がある仕事と、正確に事務処理を終えることに価値がある仕事は違う。」（小林さんの 12/6 の言葉）を、目的の文と分けて残した。
- 戻し方：控え `drafts\事業設計仮説\控え_束1_20261206\全体の指示書_backup_20261206_目的の文の差し替え前.md` から戻す。
- 見直す時：遅くとも 2027-01-29（DEC-041 と同じ日）。

---

### DEC-046｜数字の基準の候補のうち、目安と線の書き分けと、目的の句を当てる（束2の残り）

- 日付：2026-12-06
- 状態：確定（依頼文 2026-12-06「束1…に…修正が反映されているかを確かめる。…続けて束2を進める。」束2を進めてよいことは、小林さん 2026-12-06「束2・束3についても、既存の設計を活かして具体的な改訂を進めてください。」数字の基準の向きは、小林さん 2026-12-06「数字の基準の改訂候補9件は、方向として賛成。」原文の場所は `drafts\事業設計仮説\候補_20261206_ClaudeCode_構造から見る改訂候補.md` 11章。小林さんの言葉は、方向への賛成と「進めてください」で、当てた文面そのものを見たうえでの承認ではない。文面の確認は、この差分を見る小林さんが行う）
- 対象：`grow3-hr-system-design-os.md`、`grow3-training-design-os.md`、`.claude/agents/sns-draft-reviewer.md`、`.claude/skills/sns-repurpose/SKILL.md` と evals、`.claude/skills/standards-authoring/references/examples.md`
- 決定（文面は、上の文書の 11-2 の候補のとおり）：
  - 人事制度設計OS「段階数の上限目安」：「上限を切る」を「目安を置く」にそろえた（11-2 ①の末尾。同じ文に「上限を切る」と「目安とする」が並んでいた）。
  - 研修設計OS 第6部の原則に「点数は、どこを改善すると参加者の学習が良くなるかを見つけ、改定の前後を比べるための手段であり、点数を上げること自体を目的にしない。」を足した（11-2 ⑥。小林さん「点数は評価の手段として残してよいが、点数を上げること自体を目的にしない。」）。同じ部に残っていた「最も点が伸びる改善1つ」を、DEC-042 で係と採点スキルに入れた言い方（「参加者の学習にとって最も効く改善1つ」）に合わせた（整合の修正）。
  - SNSの検品の係：「出す前に必ず直す」ものは件数に含めず、すべて書く。10件程度に絞るのは、それ以外（11-2 ⑤）。
  - SNSのスキル：親投稿の3行・120字に、何のための目印かを1句添えた。検証条件に「読む理由が親投稿だけで伝わる」を1つ足した（11-2 ②。目的の句は、文面に無かったので、AIの見方として書いたもの）。既存の検証条件は、ゆるめていない。
  - 基準書づくりのスキルの事例5に、配点は当時の例である、という注を足した（11-2 ⑥の取り残し）。
  - 正本の点検（`knowledge_build.py build`）：人事制度設計OS と研修設計OS は「STALE（構造的変化なし）」で、道具が `metadata_source_hash` を作り直した。構造の変化の警告（承認が要るもの）は出ていない。
- 今回当てていないもの（候補の文書が、決めてからとしているもの）：11-2 ②の「1投稿500字」（媒体の上限かどうかが未確認）／③ブログの理論名（「1つまで」を目安とするか上限とするかを、書くときの実感を小林さんに確かめてから。正本 `grow3-blog-writing-context.md` に、別のセッションの未コミットの変更もある）／④財務の指標定義書2節（基準書づくりの工程で。小林さんの相場観の確認待ち）／⑦採点スキルの軸1の名前「座学偏重」（係・判断スキルの参照・検証条件をまとめて変える必要がある）。
- 束1の確認：`drafts\事業設計仮説\小林さんの返事_20261206_束1への修正.md` の1と3の各項目を、全体の指示書・リポジトリの指示書・判断スキルと参照・記憶メモの索引に当てた。抜けは無かった。判断スキルの事例3にある「2回目が見えた時点で」は、例外が単発か再発かの見分けで、訂正の回数の基準ではないので、そのまま。
- 束2のうち、すでに済んでいたもの：人事制度・ブランド・発信のスキルの案内の型（DEC-042〜044）、全体の側の `training-reviewer` を外すこと（DEC-043）、相場比（DEC-043・044）。全体の側の `legal-fact-checker` は、DEC-043 で残すと決めたので、外していない。
- 戻し方：このコミットを戻す。
- 見直す時：遅くとも 2027-01-29（DEC-041 と同じ日）。

- 追記（2026-12-06 夕方。小林さんが4か所を確認）：人事制度の段階数、研修設計の点数、SNS検品の10件は「現在の文面でよいです」。SNSのスキルの親投稿は、小林さんの文面に直した。
  - 小林さんの言葉：「『3行・120字』は合否の上限ではなく、短く書くための目安にします。」文面：「親投稿：最初の画面で読む理由が伝わり、続きを読みたくなる長さにする。手動改行3行・120字を目安に、まず短く書く。端末上の自動折り返しは行数に含めない。収めるために読む理由を削らない。完結させず、続きを読む理由を残す。」（文面は小林さんの文のまま。行の折り方だけファイルに合わせた）
  - 外した文：「その目印が3行・120字。手動改行で3行以内、かつ120字以内とする。」「収まらない場合は行を増やさず文を削る。」（小林さん「これと矛盾する『3行以内、かつ120字以内とする』や、evalsの数値による合否条件も整合させてください。」）
  - 検証条件（`.claude/skills/sns-repurpose/evals/evals.json`）：「手動改行3行以内かつ120字以内である」を、「読む理由を保ったまま短く書かれている（手動改行3行・120字は目安で、数字だけでは合否を決めない。目安を超えた場合は、超えた分が読む理由に要るかを見る）」に直した（テストのあと、owner-reviewer の指摘で「目安を大きく離れていない」の句を外した。テストの親投稿6本は、どれも目安の内だったので、判定は変わらない）。「（3行以内のフック）」の2か所を「（短いフック…）」に直した。「読む理由が親投稿だけで伝わる」の条件は残した（小林さん「追加条件は残し、その条件を含めてテストしてください。」）。
  - SNSの検品の係（`.claude/agents/sns-draft-reviewer.md`）：「sns-repurposeの上限（親投稿は手動改行3行以内・120字以内、各投稿500字以内）」を、親投稿は目安（合否の上限ではない。収めるために読む理由が削られていないかを見る）、各投稿500字以内はそのまま、に書き分けた（整合の修正）。1投稿500字は変えていない。
  - テスト（Sonnet、2ラン）：直した条件9と、足した条件10は、2ランとも PASS。1本は 10/10。もう1本は、今回直した所とは別の条件7（創作なし）と条件8（1投稿1論点）が FAIL で 8/10（スキルは直していない。記録は `.claude/skills/sns-repurpose/evals/runs/2026-12-06_taskC_sonnet.md`）。
- 追記（2026-12-06 夕方。研修レビューのテストの条件10）：小林さん「確認事項に回したという理由だけで指摘から除外しません。今回の休憩のように実施可能性の問題を指摘した場合は、確認結果に応じて時間割をどう直すか、条件付きの代替案を添える方向で、採点スキルと条件の整合を取ってください。単に『先方に確認』とするだけでは合格にしないでください。」
  - 採点スキル（`.claude/skills/coaching-training/SKILL.md`）の「採点前の原則」に1項：先方への確認が要る指摘（時間・会場・人数など、実施できるかに関わるもの）も、確認事項に回したという理由で指摘から外さない。確認の結果に応じて時間割やワークをどう直すかを、条件付きの代替案として添える（時間割に関わるときは、どの場合も分数と合計まで書く）。「先方に確認」とだけ書いて終えない。
  - 条件10（`.claude/skills/coaching-training/evals/evals.json`）：確認事項に回した指摘も数える。実施できるかに関わる指摘には、条件付きの代替案が付いている（「先方に確認」とするだけでは不合格）。前より厳しい条件になった（AIの所見）。
  - テスト（Sonnet、4ラン）：1項を足した版で2ラン（10/10 と 9/10。9/10 の1本は、条件付きの案の片方に分数と合計が無かった）。「どの場合も、分数と合計まで書く」を足した版で2ラン（2本とも 10/10）。記録は `.claude/skills/coaching-training/evals/runs/2026-12-06_sonnet_run4-7.md`。「分数と合計まで書く」の句は、1段目の結果を見てAIが足したもので、小林さんの言葉ではない（判断スキルの「研修なら時間配分…まで」と同じ向き）。テストは「どの場合も、分数と合計まで書く」の文で流し、そのあと owner-reviewer の指摘で「時間割に関わるときは」と範囲を狭めた（会場や人数の案に分数は当てはまらないため）。狭めた文では流し直していない。

---

### DEC-047｜支援OSと事業モデルに、顧客に返す価値の候補5件を [仮説] として置く

- 日付：2026-12-06
- 状態：確定（依頼文 2026-12-06「候補 3-①、5-①、2-①、2-②（支援OS）と 5-②（事業モデル）を、その文書の文面どおり、[仮説] の印を付けて当てる。小林さんは向きを確かめ済みです。3-①の経営者への問いも入れる。」文面は `drafts\事業設計仮説\候補_20261206_ClaudeCode_顧客に返す価値から見る改訂候補.md`）
- 対象：`grow3-support-os.md`（draft）、`grow3-business-model.md`（draft）
- 決定：
  - 支援OS 第2部「北極星の二階建て」：北極星の向きは大きくなることとは限らず、適切な規模と範囲を経営者が自分で選べることも北極星に含める（2-①）。二層は行き来し、整合を保てる期間が長くなることを、成長の一つの現れとして見る（5-①）。
  - 支援OS 第3部「重要判断点の探し方」のAの段：経営者が制約だと思っているものが、お客さんが感じている価値の源になっていないかを、逆向きにも問う（2-②）。
  - 支援OS 第5部「統制深度が調整している変数」：変数に「上位者が何に考える力を使えるか」を足し、統制深度を決めることは経営者の考える力を何に使うかを決めることでもある、と続けた。経営者への問い「この1週間、社長の頭は、何を考えることに使われましたか。そのうち、社長にしか考えられないことは、どれでしたか。」を置いた（3-①）。
  - 事業モデル 第4部「月次対話」のフォーマット：必要なときに使う問い「遠くに置いたものと、この1か月の判断が、食い違った所はありましたか。」（5-②）。
- 候補の文面との違い：2-①・2-②・5-② に [仮説] の印を足した（候補の文面には印が無い。依頼の指示）。3-① は、変数の語と、続く文と、問いのそれぞれに印を付けた。印は、既存の文の途中に入るので、「（「…」からここまでは [仮説]）」の形で、どこからどこまでが仮説かを書いた（owner-reviewer の指摘。後ろの既存の文に掛かって読めるため）。ほかの文は、候補の文面のまま。
- 位置づけ：どれも実際の面談・研修では使っていない。[仮説] は、支援OSの凡例の「未検証」。支援OSの3か所は、見出しが [検証中]（実案件で確かめている段階）の段・部の中（第2部「北極星の二階建て」、第3部、第5部）で、範囲を書いた印として置いた。事業モデルの月次対話は、見出しが [仮説] の段。2-①の「大きくできない／大きくしないことを選ぶ」と 2-②の問いの形は、GPT の文が元（候補の文書に記載）。3-① は、小林さんの言葉（個人が何に仮説を持つか）を上位者の話へ広げたつなぎで、対話記録に「組織への適用は比喩的拡張」という留保がある。
- 反映後の確認：DEC-046 とあわせて、差分を owner-reviewer に1回通した。写し違いは無かった。印の範囲の書き方と、DEC-046 の承認の範囲の書き方を直した。文面は変えていない。小林さんの判断材料として返ったこと（文面は変えていない）：①2-①の「大きくできない／大きくしないことを選ぶ」は、二択として使われやすい ②3-①の1文目「統制を深くすると…確認と承認に使われる」は断定の形で、統制を価値中立に書いている既存の文より、統制を損とする向きに寄る ③3-①の問いは第5部に置いたので、第4部「最小検証の型」を使う人が気づくかは別 ④SNSのスキルで「その目印が3行・120字」と「以内とする」が並び、目印と線が混ざって読める。
- 当てていないもの：発展-③（3-① の問いに足す、見分ける問い）。候補の文書は「3-① と一緒に当てる」としているが、今回の依頼の対象に入っていないので、候補のまま。候補 2-③・2-④・3-②、発展-①〜⑥も候補のまま。
- 戻し方：このコミットを戻す。
- 見直す時：実際の面談で使ったとき（印を [検証中] に変えるかを、小林さんが決める）。遅くとも 2027-01-29。

### DEC-048｜4つの論点を、既存の6つの考え方の関係として正本3本に反映する

- 日付：2026-12-06
- 状態：確定・2026-12-06承認（`drafts\事業設計仮説\レビュー_20261206_ClaudeCode_正本3本の改訂.md` の DEC-048（案）を、文面のまま確定の記録にした）
- 対象：`grow3-frameworks.md`（canonical）、`grow3-support-os.md`（draft）、`grow3-business-model.md`（draft）。研修設計OSは変更なし。
- 経緯：2026-12-05〜06 の対話（`drafts\事業設計仮説\候補_20261205_仮説から適切なポジションへ_対話記録.md` ほか）から、①圧縮と解凍・認知資源、②「任せられない」という見方が関わり方とともに固定される循環、③目的・仮説・見直す条件を残して次につなぐこと、④統制と自由・没頭と俯瞰、の4論点が出た。照合と発展の候補MD（同フォルダ `照合_20261206_…`・`発展_20261206_…`）を材料に、4つの独立した追記にせず、既存の「認知の非対称性」「暗黙知の循環」「制約と余白」「統制深度」「北極星と短期の往復」「体験と内省」の関係として書き直した。Gemini・GPT のレビューと Claudeチャットの読みを受けて、もう一度直した。
- 決定：
  - frameworks：「認知の非対称性」のメモの等式「モノサシの言語化＝メンタルモデルの可視化＝非対称性の縮小」を「縮める入口」に弱め、縮まったかは受け手が判断に使えたかで分かる、とした（同じ等式の写し2か所も直した）。非対称性は逆向きにもあり得る（上司が部下の判断する場面を見ていないと、評価の材料が増えにくい）。「制約が余白と熱狂を生む」に「制約が余白になる条件」を足した（スポーツでは、ゲームの目的が共有されたうえで枠の中で選び工夫できることが熱中につながりやすく、試合後に振り返る場があると経験を次の材料にできる。仕事では、目的が伝わらず、選べる所がなく、短い間隔の確認だけが入ると、同じ制約が統制として感じられる。時間軸と、入り込む・離れるは別の軸）。「暗黙知の循環」に「縮める向きと開く向き」を足した。「制約が余白と熱狂を生む」の接続するフレームに「動機の古典（フロー）／メタ認知」を足し、「認知の非対称性モデル」の行を「共有されたルールは、非対称性を縮める入口」に直した。frameworks には [仮説] の凡例を作らず、未検証の因果は支援OSへ置いた。構造原型①に一度足した「見立ての側」とレバレッジの1文は外した（後者は支援OS 第1部へ移した）。
  - 支援OS：第1部「現場語化の翻訳原則」に、翻訳ができたかは受け手がどう読み判断に使ったかで分かる、の1文。第1部「人を見るときの原則」のかぎかっこの原則文を改訂した（承認済みの原則文の改訂。旧「観測事実と能力の評価、原因仮説を分け、経験と振り返りを通じて見立てを更新する。」→新「観測事実、現在地の暫定評価、原因仮説を分ける。経験と振り返りを通じて観測事実を増やし、暫定評価と原因仮説を更新する。」。直後の人を見る4層と語をそろえた）。同じ段に、暫定評価は更新される機会があって初めて暫定にとどまる、の段（「任せられない」は②暫定評価として書き、③原因仮説と混ぜない）。第4部に、上司と部下の間にも同じ循環が小さく回り、往路の断絶・復路の断絶・見直しの手がかり（何が見えたら考え直すかを残しておくと受け止めやすくなる）を分けて読む3文。第5部：「①に居座る」に暫定評価の1句。ミドルの翻訳に時間軸の変換。「ミドルの機能＝翻訳」の成長の文を改訂した（旧「会社の成長は『人数が増えること』ではなく『選択を分散させなければならなくなること』」→新「組織の規模や仕事の複雑さが増し、社長一人の判断では回りにくくなる局面では、判断点を分け持つ必要が生じる。その範囲は、事業の形と目指す規模に応じて決める」。成長を規模の拡大と同じにしない、という小林さんの見方（2026-12-05 対話記録8節「経済的規模の拡大が必ずしも正しいとは限らず」）と、支援OS 第2部の既存の文「北極星の向きは、大きくなることとは限らない」に合わせた。文面は指定どおり。括弧内の例「創業期＝…→理念・制度・文化が選択接続インフラになる」は一つの経路の例で、すべての会社の成長経路ではない）。「統制深度が調整している変数」の後に小見出し「構造を変えて両立させる道と、上位者の考える力 [仮説]」。第6部：橋渡し仮説に、何が見えたら考え直すか・いつ見るかを残しておくとつなぎやすくなる、の段（必要条件にはしていない）。6項目と顧客の側の続きの違い。第8部の対応表。第9部：言語化によって判断が分解されることがある、の2文（2文目は、言語化した判断過程を、判断した本人が「そうじゃない」と言える形で読み直し、何のための判断かと一緒に残す、という読み直しの扱い）。第9部「将来この見立て（月次対話等）を他者へ渡すとき」を「将来この支援（月次対話等）を」に、第8部の「Grow3自身の見立て判断の言語化」を「Grow3自身の支援の判断の言語化」に直した。改訂した段落の「見立て」のうち暫定的な考えを指すものを「仮説」に直した（小林さん 2026-12-05「基本的にわしは『見立て』って言わんのよね。『仮説』の方がしっくりくるかな？」）。
  - 事業モデル：第3部「接点をつなぐ具体的な仕組み」に、残すのは結論ではなく続き、の段（今の形は Grow3 が尋ねて始める、と添えた）。第4部「月次対話」の商品価値に、入り込んでいる経営者が離れて見直す時間でもある、の段。
- DEC-047 との関係：DEC-047 の判断材料②（「統制を深くすると…確認と承認に使われる」が統制を損とする向きに寄る）は、この改訂で、考える力を使うのは統制の深さではなく、判断点を上に留める場合と、基準が渡らないまま裁量にする場合、と書き直したことで扱った。判断材料③（第5部の問いに第4部の利用者が気づくか）は、第4部の追記から第5部「権限移譲」を指したことで一部扱った。
- 小林さんの言葉を元にした所：支援OS 第5部の新しい小見出しの「目的と判断基準を共有すると…構造を変えて同時に改善できる場合がある」「片方ずつ時間差で進める方法もあるが、それだけが道ではない」（`候補_20261205_第3ラウンドへの持ち越し論点.md` の1の見出し「二律背反の両立は、時間差だけでなく構造の変更でも実現する」、9行【本人】「自由と統制→目的・判断基準の共有」「時間軸は重要だが唯一の方法ではない」。「片方ずつ時間差で」の語は同じファイル12行の【応答】（Claudeチャット）に由来し、本文は両者を合わせて書いた）。frameworks「制約が余白になる条件」（対話記録5節「短い時間軸でコントロールされすぎると余白がなくなり組織に遠心力が働く／長い時間軸で共感されるビジョンの枠組みの中で余白を置くと仕事への魅力が増し、組織に求心力が働く」。「遠心力」の語は、マーケティングOS 第23節の意味と違うので本文では使っていない）。時間軸と入り込む・離れるを分けた一文（対話記録6節、時間軸を直線的に捉えないという小林さんの修正）。
- 本文から外した由来（本文には [仮説] の範囲の表記だけを残した）：
  - AIとの協働からの類推：支援OS 第1部「部下の側にも、例えば確認しておけば失点しないという見方が同じように残り、二つが互いを支えることがある」。支援OS 第6部「見直しは、日付で来るものと、事実で来るものの両方で起こる」（AIとの協働の記録の点検で見えた形）。frameworks「理由ぬきで渡った基準は…使われずに死蔵したりすることがある」も、AIとの協働で理由を落とした要約から同じずれが出たことが元の一つ。
  - 小林さん自身が言語化の過程で経験したこと：支援OS 第9部「言語化によって、もともとつながっていた判断が分解され、意図と違う形になることがある」（AIとの対話で考えを言語化する過程で、小林さんが繰り返し経験したこと。`候補_20261205_Claudeチャット_記録に現れた変化の読み直し.md` 11行。この行はClaudeチャットが小林さんの補足を要点にまとめた文で、原文の発言は未確認。元の経験は「AIとの対話で分解された」ことで、本文の「言語化によって分解される」への一般化は類推）。frameworks「言語化を急ぐと、もともとつながっていた考えが分解され、浅くなることもある」も同じ経験が元。AIとの協働からの類推とは分けて扱う。
  - 思考特性の違うAIの試行（2026-12-06）と小林さんの補足から：frameworks「縮めるときには、判断どうしの関係と、その基準が作られたときの条件が落ちることがある。書かれた基準は過去の判断を写したもの…」（試行の D「書かれた基準は過去の結晶」と、読み直し63行の小林さんの補足から出た問い「構造化で、もともとあった関係を壊していないか」）。
- 位置づけ：どれも実案件では使っていない。支援OS・事業モデルは [仮説] の印と範囲を書いた。frameworks は印を使わず、関係と条件の書き方にとどめた。
- 決めていないこと：月次対話の手順・記録欄・試す順、顧客に選んでもらう問い。
- 戻し方：このコミットを戻す。
- 見直す時：支援OSの [仮説] を実案件で使ったとき（印を [検証中] に変えるかを小林さんが決める）。遅くとも 2027-01-29（DEC-047 と同じ日）。

### DEC-049｜人時生産性と研修・制度・1on1の関係を「つながるかを見る」に改め、数字に収まらない価値を別に確かめる。労働分配率の同業比較は、違いを残したまま目安として使う。第4部から第5部の問いを指す

- 日付：2026-12-06
- 状態：確定・2026-12-06承認（`drafts\_やりとり\採否_20261206夜_小林さん_正本改訂と未コミットの変更.md` の A の1〜3。文面は小林さんの採否で確定したもの。ブログ正本の文だけは、採否の考えに合わせて Claude Code が作った）
- 対象：`grow3-marketing-os.md`（canonical）、`grow3-blog-writing-context.md`、`grow3-frameworks.md`（canonical）、`grow3-support-os.md`（draft）
- 決定：
  - マーケティングOS 37節の表の人時生産性の行：旧「研修・制度・1on1はすべてここに収束する。」→新「研修・制度・1on1が仕事をどう変え、この数字につながるかを見る。同時に、関係性や納得感など、この数字だけでは捉えきれない価値も確かめる。」。ブログ正本 第4節「経営数値との接続」も同じ考えで、旧「研修・制度・1on1はすべて人時生産性の向上に収束する」→新「研修・制度・1on1が仕事をどう変え、人時生産性の向上につながるかを見る。関係性や納得感など、数字だけでは捉えきれない価値も確かめる」。
  - frameworks「MQ会計」の労働分配率の行に足した：「同業の数字と比べるときは、割る数、人件費に含める科目、対象企業の範囲に違いがあり得ることを確かめる。分かる違いは明示し、そろえきれない部分は残したまま、比較を仮置きの目安として使う。高い・低いだけで結論を出さず、自社の数字がそうなる理由を考える材料にする。」
  - 支援OS 第4部「最小検証の型」の末尾に足した：「社長自身の考える力の使われ方を見る際は、第5部の経営者への問いを参照する。」（DEC-047 の判断材料③。面談の順番に読めないよう、「このあとに」「続けて使える」の案は採らなかった）
- 小林さんの言葉（2026-12-06、採否ファイルの写し）：
  - 人時生産性：「定量と定性があるとおもうけど、組織として方向性を揃えるためには定量が必要、定量は必ず人時生産性に集約される。定量的に共通の利害握るにはここしかないとは思うよ。定性だといろいろやり方があると思うけど」
  - 労働分配率：「厳密には難しいと思うよ。科目処理は税理士任せなところ多いし多くの会計事務所は会計的な正しさより税務会計メインで税額計算さえできればいいので。それで仮置きするのが一番実態にあうと思う」
- 書き方の判断：小林さんの考え（人時生産性が、賃上げと組織の方向を共有する中心の数字になる）は、確定した文面では、既存の「賃上げの根拠になる」に「つながるかを見る」と「数字だけでは捉えきれない価値も確かめる」を足す形で入った。「中心の数字」「方向を共有する」という言葉そのものは正本に入っていない（入れるかは、ブログで賃上げを扱うときなどに小林さんが決める）。正本で「定量はすべてここに集約される」とは言い切らない（MQ の総額や利益など、ほかの数字の役割が消えるため）。労働分配率は「そろえてから比べる」案（Claude Code の最初の案）をやめ、違いを確かめたうえで、そろえきれない部分を残したまま目安として使う形にした（確定した文面のとおり）。呼び名「労働分配率（人件費÷MQ）」は変えていない。
- 根拠として残すもの（本文には書いていない）：TKC経営指標（BAST）の労働分配率は、公開ページ（分析項目の一覧 No.34・用語解説）で「人件費（当期労務費＋販管人件費）の固定費分 ÷ 限界利益 × 100」、人件費に役員報酬と製造原価の労務費を含む（`drafts\事業設計仮説\根拠_20261206_Claudeチャット_BASTの労働分配率の定義.md`）。変動費の科目、固定費分の線引き、速報版の算式が同じかは確かめられていない。例として本文に書くときは「固定費分」を落とさず、変動費として除かれる範囲は未確認と残す。BAST の算式で各社の会計処理まで厳密に補正できる前提にはしない。
- 残る食い違い：指標定義書 v0.2（draft）§4 は「MQ雇用人件費比率…『労働分配率』とは呼ばない」としている。指標定義書を承認するときにそろえる。
- 戻し方：DEC-049・DEC-050 は1つのコミットなので、そのコミットを戻すと両方が戻る。片方だけ戻すときは、該当する行を手で戻す。
- 見直す時：ブログで賃上げを扱う記事を書くとき。給与と粗利の1枚を資産化するとき。指標定義書を承認するとき。

### DEC-050｜基本循環を「見る → 課題と仮説を一緒に置く → 実装する → 確かめる → 仮説を更新する」にし、方法論の「見立て」を指しているものごとに読み分ける

- 日付：2026-12-06
- 状態：確定・2026-12-06承認（採否ファイルの A の4〜6。小林さん「１は「仮説」にしたいね。」「２案を採用」「３案を採用」。差分は `drafts\事業設計仮説\差分_20261206_ClaudeCode_4-4a_基本循環と仮説の意味.diff`・`…_4-4b_見立ての型などの呼び名.diff`、全行の表は同フォルダの `レビュー_20261206_ClaudeCode_正本改訂4件_人時生産性・労働分配率・第4部の案内・見立て.md` 付録A）
- 対象：`grow3-support-os.md`（draft）、`grow3-business-model.md`（draft）、`grow3-frameworks.md`（canonical）、INDEX.md
- 決定：
  - 基本循環の言い方を変えた（語の置き換えではなく、循環の改訂）。旧「見る → 見立てる → 実装する → 確かめる → 見立て直す」→新「見る → 課題と仮説を一緒に置く → 実装する → 確かめる → 仮説を更新する」。何を課題とするかは価値の選択で、仮説は原因の見方。「見立てる」は両方を指していたので、両方を書いた。事業モデルの背骨・VP・商流・ループ・顧客選択の集約の文も「仮説 → 実装 → 仮説の更新」にそろえた（背骨・VP・商流は、「課題」の語を落とした短縮形。支援OS 第1部の3レイヤーの行は、同じ行の「課題を置く」に合わせて「課題を置き直す」にし、事業モデルの顧問の文も「課題を置き直す関係」にした。「課題と仮説を置き直す」とそろえるかは、見直すときに決める）。
  - 方法論の「見立て」を、一括置換せず、文脈ごとに読み分けて替えた。仮説を指すもの→「仮説」。人がものを見る角度→「見方」（支援OS 原則1・3、事業モデルの選別基準②）。現在地の暫定評価→ frameworks では「仮に置く」「仮に読む」「傾きを読む」（「見る」にすると、支援OS の4層が分けている観測事実と暫定評価が混ざるため）。支援そのもの→「仮説を立てる力」。社会構成主義の2か所は「診断」。支援OS 第4部のメタ問いは「問い直す」、第6部は「2軸で位置づける」。
  - 支援OS と事業モデルのステータス表記の末尾に「本文中の「仮説」は、置いて試して更新するものを指し、節見出しの [仮説]（未検証）とは別。」
  - 支援OS 原則4（かぎかっこ）：旧「…その結果から、次の見立てと目指す方向を更新する。」→新「…次の仮説と目指す方向を更新する。」。9月初めに小林さんがチャットで送った文面で、小林さんの了承を得て1語を替えた。
  - 呼び名：支援OS の見出し「（見立ての型）」→「（何を見るかの判断の型）」（冒頭の役割分担、事業モデル冒頭の写しも）。事業モデル冒頭「見立ての方法論は」→「支援の方法論は」。3枚のレンズの別名「見立てシリーズ」を外し、「人を見る見立て」などを「人を見るレンズ」などにした。frameworks の別名「見立てOS」（2か所）→「支援OS」。DEC-024 の決定文「OS（How・When・Why：見立ての型）」は書き換えず、この DEC で「何を見るかの判断の型」と読み替える。
  - 商品名：別名の案（「組織を見るセッション」など）は採らなかった。事業モデル 第7部「固定しない項目」の項に「「見立てセッション」は検討時の仮称で、対外的な名称は未定。対外的な名称としては使わない。」を足した。小林さん「見立てセッションってダサくない？(笑)何て名前にするかはまた考える」。
- 替えていない所：事業モデル 第3部の表の段階名「見立て」、第6部の復路「→ 見立て →」、「一緒に見立て直すこと自体に価値がある」（入口商品と顧客の言葉の形。名前と HP の言葉を決めるときに一緒に見る）。支援OS・frameworks の「経営の見立て」（支援の種類の名前）。第4部の名前の候補「月次見立てセッション」（候補の記録）。frameworks『問いのデザイン』の項（本の用語）、「研修設計の見立て」（研修設計OS の段階名を指す）。
- 決めていないこと：HP の「一緒に見立てる」（顧客向けだから残す、とは決めていない。発信を見直すときの対象）。マーケティングOS の発信の言葉「構造を見立て」など。商品の名前。研修設計OS の7ステップの段階名「2. 見立て」。レポートの「行動定着の見立て」。
- 小林さんの言葉を元にした所：2026-12-05 対話記録 1節「基本的にわしは「見立て」って言わんのよね。「仮説」の方がしっくりくるかな？」。2026-12-06 の採否（上の状態の欄）。
- 戻し方：DEC-049 と同じ（1つのコミット）。
- 見直す時：商品の名前を決めるとき。HP・発信の言葉を見直すとき。

### DEC-051｜研修設計OSとコーチング研修OSに、参加者・部下が自分の仮説を持つ機会を書き、何に仮説を持つかを選ぶことを歯止めとして同じ段落に置く

- 日付：2026-12-06
- 状態：確定・2026-12-06承認（小林さんの採否。受けた指示の原文は `drafts\_やりとり\採否_20261206夜_小林さん_研修OSの仮説の機会.md`。候補は `drafts\事業設計仮説\候補_20261206_ClaudeCode_研修設計OSとコーチング研修OSの照合.md` の候補1-①・1-②）
- 対象：`grow3-training-design-os.md`（canonical）、`grow3-coaching-training-os.md`（frontmatter なし）
- 経緯：2026-12-05〜06 の対話から残った3論点（部下が自分の仮説を持つ機会／経験と振り返りの往復／学習の質は時間の比率や回数だけでは測れない）を両OSと照合した。往復と学習の質はすでに書けていた（研修設計OS 第1部・第3部・第6部、DEC-040・DEC-046）。「仮説」は講師の側にしか書かれておらず、参加者・部下が自分の仮説を持つ機会が無かった。
- 決定：研修設計OS 第1部の「何を発見するかは固定しない」の段落（講師の仮説の扱い）の後と、コーチング研修OS 第2部「使い分けの原則」の後に、それぞれ1段落を足した（文面は本文を正とする）。研修設計OSは候補の文面のまま。コーチング研修OSは、1文目だけ小林さんの採否で「引き出す関わりは、部下が自分なりの仮説を持って動き、結果から学ぶ機会を残せる。」に直し、2文目以降は候補のまま。
- 出どころ（小林さんの言葉と、AIの編集を分ける）：
  - 小林さんの言葉を元にした所：「仮説を持たずに動くと…学びが薄い」（両OS）は、2026-12-05 対話記録（`drafts\事業設計仮説\候補_20261205_仮説から適切なポジションへ_対話記録.md`）1節「自分なりの仮説を持たずに実行しても学びが薄いと思うんよね。」を文の形に整えたもの。「すべての動き／仕事に仮説を求めない」と、研修設計OSの「論点に絞る」、コーチング研修OSの「限られた考える力を何に使うか」は、同2節「何に対しての仮説を持つのか？といのも結構ポイントだと思うんですよね」と、2026-12-06「私が大切にしているのは、限られた認知資源を何に使い、何に対して仮説を持つのかという考え方です。」（`研修開発\_package\00_共通仕様.md` 追記待ち）を、研修の設計と上司・部下の関係に当てたもの（当てたのは AI）。研修設計OSの「一度動いたあとの次の一手にも生まれる」は、同5節「やってみる、わかるをぐるぐる試行錯誤する中でできるようになる。」を研修の設計に当てたもの（当てたのは AI）。
  - GPTの要旨を材料にした AI の編集：コーチング研修OSの「答えや手順を先に渡し続けても」（対話記録1節の GPT 応答の要旨「管理職が正解や手順を教えすぎると仮説を持つ機会を奪い得る」）。「動きやすい」は、その推量を断定にしないための AI の言い方。研修設計OSの「ずれとして読める」（同節の GPT 要旨「期待と実際の差に意味が生まれる」に近い）と「仮説を持てる余地」（GPT の「仮説を持つ機会」から）。小林さんの発言としては記録しない。
  - 既存の正本から：「丸投げしても」と「うまくいってもいかなくても学びが薄い」は、frameworks「GROWモデルと『任せる設計』の同型性」の「丸投げだとこのサイクルが回らない。判断の根拠がないまま動くので成功しても失敗しても学べない。」から。教えすぎの場合まで広げたのは AI の組み合わせ。「講師の仮説を当てさせることではない」は研修設計OS 第1部の既存の文から。
- 採らなかった案：
  - 候補2-①（コーチング研修OS 第4部、質問例シートの後に「『確認』で本人が決めたことは、次の面談で、やってみて分かったことを持ち寄る材料になる。」）。既存の質問例（「次回どんな報告をいただけますか？」）から読めるため。
  - 既存の「見立て」の局所的な置き換え（研修設計OS 第1部の学習の最小機構「見立て直し」、「講師の見立ても問い直す」、7ステップの「2. 見立て」）。今回は置き換えない（DEC-050 の「決めていないこと」のまま）。
  - 研修設計OS 第1部「講義と対話・体験の組み合わせ」（DEC-040）に「時間の割合を、回数など別の数え方に置き換えない」を足す案。係・採点スキル・判断スキルの研修の参照に回数で数える記述は無く（2026-12-06 確認）、足すと回数の物差しを否定の形で呼び込むため。
- 足していないもの：研修の手順、記入欄、回数や時間の合否基準。見出しは変えていない（knowledge_build は「STALE（構造的変化なし）」で hash を再生成し、`--approve` は使っていない）。
- 位置づけ：実案件ではまだ使っていない。
- 外す・見直す目安：両OSの段落が、ワークの前に予想を書かせる記入欄や、毎回仮説を言わせる進め方の根拠として使われ始めたら、外すか書き直す案を AI が出し、小林さんが決める。見直す時は、反映後に研修設計の案件が1つ終わったときの見直し（共通仕様の「案件が1つ終わるごとの見直し」と同じ時）。
- 戻し方：このコミットを戻す。どちらも段落を足しただけなので、その段落を消しても戻る。

### DEC-052｜研修設計OSと支援OSで、個人・メンバーどうし・組織の循環を、既存の記述の参照と短い追記でつなぐ

- 日付：2026-12-07
- 状態：確定・2026-12-07承認（小林さんの採否。受けた指示の原文は `drafts\_やりとり\採否_20261207_小林さん_研修と経営の循環と試行.md` の A。候補は `drafts\事業設計仮説\候補_20261207_ClaudeCode_研修と経営と人の成長の循環_正本の改訂候補.md` の束1〜4）
- 対象：`grow3-training-design-os.md`（canonical）、`grow3-support-os.md`（draft）
- 経緯：研修・経営・人の成長が複数の循環としてつながるかを、関係する正本と照合した。個人と組織の往復、上下の入れ子の循環は書けていたが、メンバーどうしの読みの違い、返りの出どころ、組織へ返るものの範囲、「個人目標」の意味、論点の分け方が読めなかった。
- 決定（文面は本文を正とする）：
  - 研修設計OS 第1部：「個人と組織の関係」の末尾に、接点は研修の中で見つけきるものとせず違和感も次の材料にする文（T1。Claudeチャットが書き直した文面を、小林さんが採用した）。「学習の最小機構」に、返りの出どころ（動いた結果・講師・ほかの参加者の読み）と、読みの違いを前提の違いとして読む文（T2）。「返りには三人の読み手」の組織の行に、考え直すかは経営が決め、組織側の変化を研修の成果として約束せず、参加者が評価を気にせず書ける条件を崩さない文（T3）。ゲームの節に frameworks への参照（T4）。設計哲学の見出しを「知識を渡すだけの場ではなく」に（T5）。
  - 研修設計OS 第2部：「課題を定義する入口」の直後に「論点の分け方」の1項（T6）。前の2つは既存の3つの記述（第1部ゲームの節、支援OS 第5部、同 第9部）への参照で、新しいのは「会社もまだ答えを持っていないこと」だけ。入口の行は検品の台帳に登録済みのため変えていない。
  - 支援OS 第4部：「組織レベルの学習サイクル」の後に、メンバーどうしのやり取りによる循環のつながりと、複数の循環（らせん）の見方の段落（S1。Claudeチャットが書き直した文面を小林さんが採用し、段落を分けた。この段落は [仮説]）。「判断点の可視化＝人の目標設定の順序」に、個人目標の意味を限り、本人の関心や違和感が意味の復路として返る文（S2。後半は [仮説]）。
- 出どころ（小林さんの言葉と、AIの編集を分ける）：
  - 小林さんの言葉を元にした所：S1 の「短期から長期へ並ぶ一本の線ではなく…らせんとして見る」は、採否のファイルが引く小林さんの 2026-11-25 の発言（「単線型じゃなくて、らせん構造の立体で捉える」）と、依頼文（Claudeチャットが書いた記述）にある小林さんの見方から。2026-11-25 の原文は照合していない。
  - 採用の形：T1・S1 の文面は Claudeチャットが書き、小林さんが採用した（採否の A）。
  - AI の編集：T2・T3・T6・S2 の文面、各所の参照の付け方。T5 の見出しの1語の直しは、DEC-040 の小林さんの文案（講義や理論も重要な材料）と第1部の見出しを整合させるための AI の編集。T3 のワークシートの例は、研修パッケージの決まり（`研修開発\_package\00_共通仕様.md`）を例として指すだけで、全研修の決まりにはしていない。
  - SSR との関係：複数の循環は SSR のスパイラルリンクと同一の理論とせず、Grow3 側の仮説として支援OS に書いた。frameworks（外部理論の地図）は変えていない（DEC-026）。
- 採らなかった案：「返りには三人の読み手」を四人にする（読む人と出どころが混ざる）。第1部に「複数のらせん」の小見出しを立てる。7ステップの「2. 見立て」に論点の区別を書き込む（進行順・記入票の根拠になりやすい）。第6部に4問目を足す（新しい採点軸になる）。ワークシートを渡さない決まりを全研修の決まりにする。frameworks の SSR の項に仮説を足す。コーチング研修OS を直す。理由の詳細は候補の MD。
- 保留：T7（第6部の3問に、論点の分け方を当てる運用の補足）は、T6 を案件で一度使ってから。T8（段階判定は一方向の線ではない）は、案件の経験を次の設計に生かす経路の試行の後に、第6部の「実施後10分検証」の行とまとめて。
- 足していないもの：研修の手順、記入欄、採点項目、回数や時間の基準。見出しは変えていない（knowledge_build は STALE（構造的変化なし）で hash を再生成し、`--approve` は使っていない）。
- 位置づけ：実案件ではまだ使っていない。
- 外す・見直す目安：T6 が「3つを必ず書く」記入欄の根拠として使われ始めたとき。T1・T2 が、参加者の望む未来を聞き出して組織目標に当てる進め方の根拠になり始めたとき。T3 が、参加者の記入や発言を社長へ返す根拠になり始めたとき。S1 の「らせん」が、SSR の診断結果を研修の成果として説明する根拠に使われ始めたとき。そのときは AI が外す案を出し、小林さんが決める。見直す時は、反映後に研修設計の案件が1つ終わったときの見直し（T7・T8 の保留も、そのときに見る）。支援OS の [仮説] を [検証中] に変えるかは、実案件で使ったときに小林さんが決める（DEC-048 と同じ扱い）。
- 戻し方：このコミットを戻す。どれも文を足すか1語を直すだけなので、その文を消しても戻る。

### DEC-053｜年間元本返済額の出所が示されていないときは、実績値と決めつけず「出所不明（unknown）」として正式判定しない

- 日付：2026-12-09
- 状態：確定・2026-12-09 小林さんの方針（「返済額の出所が不明な場合は、実績値と決めつけず、出所不明として正式判定しない扱いにしてください。評価の再実行と、計算プログラム側の仕様との整合も確認してください。」）。文面と名前（`unknown`・`ANNUAL_PRINCIPAL_REPAYMENT_SOURCE_UNKNOWN`）は Claude Code が決めた
- 対象：`docs/financial-analysis_指標定義書_v0.2.md` §18（draft）、`financial_calc.py`、`.claude/skills/financial-analysis/SKILL.md`、`tests/`、`evals.json`（id 4・9・10）
- 決定（DEC-007 の由来区分に1つ足す）：
  - 返済額の数値はあるが、出所（返済予定表に基づく値か、当期の実績返済額か等）が示されていないときは `unknown` とする。`actual_proxy`（実績と分かっている代用値）とも `missing`（数値が無い）とも区別する。比率は参考値として出し、`judgment_status=screening_only`、警告コード `ANNUAL_PRINCIPAL_REPAYMENT_SOURCE_UNKNOWN`。正式判定には返済予定表（今後12か月の元本返済予定額）が要る。
  - 項目名（「返済予定額」など）、C/F の欄にあること、B/S の借入金の純減との一致から、出所を推し量らない。B/S の増減から逆算した値は unknown にも入れず、missing とする。
  - `analyze_period()` は、出所の指定が無いとき scheduled とみなさず unknown として扱う（2026-12-09 以前は常に scheduled だった。リポジトリ内の呼び出しは scheduled を明示する形に直した。リポジトリ外では、自分の中に写しを持つ道具が1つあるだけで、この変更の影響は受けない）。
- 理由：参考実行で、出所が書かれていない同じ返済額を、係が一方では実績の代用値、もう一方では予定値として扱った。実案件の決算資料でも、出所が書かれていないことは起こる。決めつけの向きによって正式な区分が出たり出なかったりするのを、入力の段で止める。
- 採用しなかった案：出所が書かれていないときは actual_proxy とみなす案（参考実行の推奨案1の初めの形）。実績値と決めつけることになるため、小林さんの方針で unknown を分けた。
- 確かめたこと：単体テスト 90件 OK（unknown の5件を含む）、スモークテスト3ケース、eval 7ケース（DEC-006 の 2026-12-09 追記）。
- 戻し方：このコミットを戻す。DEC-006 の追記も同じコミットに入っている。
- 見直す時：financial-analysis を実案件で次に使ったとき。指標定義書を承認するとき。

### DEC-054｜一時ファイルは、作ったAIが要る記録を確かめて作業の最後に消す。小林さんに個別に報告・確認しない。_to_delete は待ち場所にする

- 日付：2026-12-11
- 状態：確定・2026-12-11承認（小林さん「修正案を承認します。ただし、_to_delete が新たな未処理在庫の置き場にならないようにしてください。」）。_to_delete の扱いの文は、この「ただし」を受けて Claude Code が足した
- 対象：`CLAUDE.md`「Grow3作業の最上位原則」の一時ファイルの文
- 小林さんの言葉（原文）：「今回の作業で自ら作成した一時ファイルについては、必要な成果物・検証記録が保存されていることを確認したうえで、既存の権限と決まりの範囲で自律的に整理してください。今後も同様です。作業の完了には後片づけまで含めてください。私が判断できない技術的な事項について、個別に確認や報告をする必要はありません。ただし、技術的な権限制約によって承認が必要になる場合は、確認を繰り返すのではなく、そもそも一時ファイルの作成方法や管理方法を改善できないか検討してください。」
- 発生原因：
  - 「作成時点で報告し、消す前に確認」は 2026-07-11（c458fc1）に入った。12-03（f93b980）に地図の決まり8に合わせたとき、例外の文を足しただけで元の文を書き換えず、同じ段落の2文が食い違った。
  - MF の Claude Code は 12-09（e35aa28）に、この食い違いを直していた（「作業の最後に自分で消し、消したものを報告に1行書く」）。しかし ENVY のリポジトリは 12-07 から origin を取り込んでおらず（17コミットの遅れ）、ENVY の Claude Code は 12-11 まで古い文を読んで作業していた。決まりを直しても、機械ごとに取り込まないと届かない。
  - 権限で止められたのは、入れ子のフォルダを `rm -rf` で消そうとしたため（名前を並べた `rm` と空フォルダの `rmdir` は止められなかった）。
  - この決定は、e35aa28 の「消したものを報告に1行書く」を、小林さんの 12-11 の言葉（個別に報告しない）で置き換える。
- 決定：一時ファイルは、その作業で自分が作った未承認の作業用の副産物に限り、作ったAIが要る成果物と確認の記録が残ったのを確かめてから、作業の最後に消す。承認前の控えは承認まで残す。個別に報告・確認せず、最終報告には残した成果物と記録の場所だけを書く。権限の承認が要るときは作り方・置き方を変える。それでも消せないものだけ _to_delete に移し（名前の頭に日付と作ったAIの名）、その作業の最終報告の先頭に場所と件数を1行書く（作ったAIが次に動かなくても、小林さんの目に入るように。owner-reviewer の指摘）。作ったAIは次の作業の最初に消す。
- 外す・見直す目安：消したあとで「必要だったのに無い」が一度でも起きたら見直す。_to_delete に、作ったAIが2回の作業をまたいで残したものが出たら、待ち場所の扱いを見直す。
- 決める人：小林さん（AIは外す・直す案を出す）
- 見直す時：次の案件が1つ終わるときの見直し
- 戻し方：このコミットを戻す。scratchpad の一時ファイルは戻せないので、残す記録を先に成果物の側へ保存してから消す。
- 他のAIの経路（小林さん「CLAUDE.md の改訂だけで他のAIにも学びが共有されたと判断せず、各AIが実際に参照する既存の指示経路との整合性を確かめてください。」→ 2026-12-11「この案で直して」）：
  - 情報資産の地図 決まり8（63行。Git外の Dropbox）を同じ形に書き換えた。
  - Codex（ENVY）が自動で読むのは `~\.codex\AGENTS.md` だけで、CLAUDE.md・地図は読まない。地図を参照せずに通じる1段落を、既存の段落の下に足した。
  - MF の Claude Code にはこのコミットで届く。MF の Codex の設定は ENVY から見えないので、`drafts\_やりとり` から MF に確かめを頼んだ（未確認）。
  - Claudeチャット・ChatGPT はローカルに一時ファイルを作らないので当たらない見込み。Cursor は Grow3 の指示ファイルがない。
  - Codex を直接使うときに、地図の0章（正本・許諾）への入口を足すかは、依頼の範囲を超えるので分けた（小林さんが選ぶ）。
- 番号：ENVY では最初 DEC-052 として書いたが、origin に DEC-052・053 がすでにあったので DEC-054 に付け直した。
- 決定時に _to_delete にあったもの：`Dropbox\00_事業資産\90_受信・未処理\_to_delete` に2件（MF の依頼処理の脚本の「生存の印」12-10、作ったAI不明の「衝突の確かめ」tmp 12-09）。作ったAIでないので Claude Code（ENVY）は消していない。

## 2026-12-13 構造承認記録：公開の最新版の記述の片づけに伴うSTRUCTURAL_CHANGE承認

新しい設計判断ではなく、公開の最新版から取引先・お客さまが分かる記述を外す片づけに伴う承認記録。

- 対象：`grow3-frameworks.md`
- 根拠：小林さん 2026-12-13 19:56・19:57「その方針で、同じような質問って意味ある？／構造が同じなら解も同じじゃない？」「今回のケースなら」（取引先の名前を役割の言い方にした 19:27 の決定と同じ形で、お客さまの社名も伏せる）。
- 検知内容：第1部の見出し（H2）1つの名前から社名を外し、「課長職研修「任せると責任」の骨格構造」にしたためSTRUCTURAL_CHANGE。見出しの数・domain／related／type／statusの変更はない。本文の構造・理論・学びは変えていない。
- 承認：`knowledge_build.py build --approve grow3-frameworks.md` で `metadata_source_hash` を再生成した。
- 同じ片づけで、この判断の記録の過去の行（2026-08-04 の構造承認記録の見出し）の社名も業種の言い方に置き換えた。いつ何を決めたかは変えていない。

### DEC-055｜研修設計OSと採点の基準の言葉を、「研修＝知識を渡す場」と読まれない形に合わせる

- 日付：2026-12-14
- 状態：確定・2026-12-14 14:52 承認（小林さん「言葉遣いの変更案は承認します。実行してください。」）。変更案は Claudeチャット（まとめ役）が書いた `drafts\_やりとり\Claudeチャットから_20261214_言葉遣いの直し_変更案（直す前と後）.md` の A。もとの点検は同じフォルダの「言葉遣いの総点検_修正点と理由」（小林さん 14:45「それでいきましょう」）
- 対象：`grow3-training-design-os.md`（canonical）、`grow3-coaching-training-os.md`、`.claude/skills/grow3-judgment/references/training-review.md`、`.claude/agents/training-reviewer.md`、`.claude/skills/training-design/SKILL.md`
- 決定（文面は本文を正とする。変更案に書いてあるとおりに当てた）：
  - 研修設計OS 第1部「研修の定義・目的・最終目的」の後に、「設計の根拠（設計する側が読む項）」の5項を置く。内容は、限定合理性、体験から学ぶこと、体験とフラットな振り返りの2つの土台、設計の語を参加者に持ち込まないこと、4つのタイプと診断を入口の仮説として持つこと。
  - 講師が主語の「〜させる」を、参加者が主語の文にする（体験→名前→実験、判断を引き出して返す場、答えにくい問い）。
  - 第4部の診断とダイヤモンドチャートのワークを、「体験のあとに、仮説として当ててみる」にする。
  - 「知識習得型・短時間講義型（講演型）」を「説明が中心の短い場（法改正の解説、制度の説明など）」にする（研修設計OS 第6部の2か所、採点の基準、係、スキル）。採点の基準の迷ったときの入口は、「管理会計（MQ）のようにゲームや演習で体験する研修は (a)。迷う場合は (a) から当て、選定理由を宣言に含める。」にする。
  - 「受講者」を「参加者」に（研修設計OS 5か所、コーチング研修OS 7か所）。講師の読みを指す「見立て」を「仮説」に（研修設計OS 3か所。7ステップの「2. 見立て」を含む）。
- 変えていないもの：
  - 採点の2つの軸を1つにまとめる話（今回は扱わない。2つの軸の中身と配点は変えていない）。
  - 研修設計OS の「チーム段階の見立て」（ワークの名前）、学習の最小機構の「見立て直し」、「講師の見立ても問い直す」。
  - 184行の自己診断と176行の「4タイプ自己診断」。
  - 採点の基準と係の5軸の中の「受講者」（変更案の対象外）。
  - この判断の記録の過去の行。
  - 部品庫（研修開発\_package）の直し（変更案の B）は、まとめ役が引き取った。講師の台詞の「好み」（C）と、本文を読んでから判断する部品（D）は今回直さない。
- あわせて直したもの：検品の台帳（`scripts/pre-delivery-intentional-uncertainty.tsv`）には、研修設計OS 第2部「課題を定義する入口」の行が登録されている。その行の写しの「受講者」を「参加者」に直した（本文と合わないと、検品で台帳エラーになるため）。
- DEC-050・DEC-051 との関係：両方とも「見立て」を置き換えないことを「決めていないこと」として残していた。今回、小林さんの承認で、講師の読みを指す3か所だけを置き換えた。ほかの「見立て」は今までどおり。
- 外す・見直す目安：「設計の根拠」の語（限定合理性など）が、スライド・台詞・提案書にそのまま出始めたとき。「説明が中心の短い場」の判定が、体験のある研修を (b) に入れる根拠に使われ始めたとき。そのときは AI が直す案を出し、小林さんが決める。見直す時は、反映後に研修設計の案件が1つ終わったときの見直し。
- 戻し方：このコミットを戻す。
- 追記（2026-12-16。この追記への承認：2026-12-16 6:14、小林さん「さっきのも意図とあってるOK」）：「変えていないもの」に挙げた研修設計OS の2か所は、2026-12-15 に「仮説」にそろえた（ebfdd87。研修設計OS の更新履歴。小林さん 2026-12-15 21:48 承認）。
- 追記（2026-12-16。この追記への承認：2026-12-16 8:34 小林さん「最後の確認はいらなくない？参加者に統一すると決めたのだから」）：「変えていないもの」に挙げた採点の基準と係の5軸の中の「受講者」は、ほかの係・スキルの10か所とあわせて「参加者」にそろえた（この追記と同じ commit。2026-12-15 21:48 小林さん承認）。
### DEC-056｜研修設計OS第2部で、目的を書くとき・直すときに通る場所から、第1部「個人と組織の関係」へ届くようにする

- 日付：2026-12-14
- 状態：確定。2026-12-14 20:11 と 20:13 に、小林さんが Claudeチャット（まとめ役）の中で差分を読んで承認した。
  - 20:11「MFの提案にのります」：①は別の言い方を採る。
  - 20:13「いいよ」：整合の節の本文の書き出しも入れる。
  - 差分は `drafts\_やりとり\MFから_20261214_研修設計OS_ゴール定義の直しの差分.md`。
- 対象：`grow3-training-design-os.md`（canonical）第2部の3か所と更新履歴。
- 決定（文面は本文を正とする）：
  - 7ステップの1（ゴール定義）：目的と目標を分けて書く。観察できる行動で書くのは目標。目的は、参加者本人が読んで、自分が考える余地があると受け取れるかを確かめる（第1部「個人と組織の関係」への参照）。組織の側だけで書くと、参加者にはやらされになる、の1文を置く。
  - 「目的・目標・訴求の整合」の見出しを「（文言を書くとき・直すとき・レビューするときに当てる）」にする。
  - 同じ節の本文の書き出しを「書くとき・直すときは、事業コンセプトと設計思想（第1部「個人と組織の関係」）を起点に」にする。
- 理由：研修の目的を書くときに、組織の側に寄せて書く滑りが2回起きた。
  - 1回目：入口商品の目的・目標の置き直し（2026-11-22）。
  - 2回目：ある会社の研修の第3回の題・目的・目標の検討（2026-12-14）。
  - 原則は第1部「個人と組織の関係」にすでにある。しかし、目的を書くときに通る7ステップの1からも、書き直すときに当てる整合の節からも、その原則が目に入らなかった。
  - そこで新しい原則は足さず、既存の原則への参照を、通る場所に置いた（DEC-039 と同じ考え方）。
  - 「自分が考える余地がある」という言い方は、第1部の「あらかじめ一致を求めず、参加者が考えられる余地を残す」に合わせたもの。目的を参加者に自分事として飲み込ませる方向に読まれないようにした。
- 変えていないもの：
  - ADDIE の設計の行の「ゴール（行動）」。
  - 整合の節の本文の、書き出しより後。
  - 更新履歴の過去の行。
  - 係・スキルの本体（この2か所を写していない）。
- あわせて行うもの：チャット側の coaching-training の写し（研修設計OS を丸ごと含む）を作り直す。
- 外す・見直す目安：
  - この反映のあとも、目的を組織の側だけで書いた案がレビューを通ったとき。
  - 「考える余地」の確かめが、目的の文を曖昧にする理由に使われ始めたとき。
  - 見直すのは、反映後に研修設計の案件が1つ終わったとき。
- 戻し方：このコミットを戻す。

### DEC-057｜出先の入口から開いた MF の対話の席は、正本を常設の作業ツリーで直し、main へは早送りの push だけで入れる（試行）

- 日付：2026-12-15
- 状態：試行（1/29 に、続けるか・確定にするかを小林さんが決める）。この決まりへの承認：2026-12-15 19:21、小林さん「確定の文４つを正本に入れてください」
- 経緯（どれも、この決まりそのものへの承認ではない）：
  - 12/15 小林さんが、箱を作る道ではなく、設定の全文を見て承認し、ふだんの入口に当てて1つずつ確かめる道を選んだ（要旨）。
  - 13:18「やってみよう」：入口の設定の差し替え。
  - 13:42「いいよ」：支援OSの2語の直し（実務A）の文。
- 対象：出先の入口から開いた MF の対話の席。机で開く会話は対象にしない。`CLAUDE.md`「AIどうしの協働」の節の末尾に足す段落の前半（作業ツリーの文）、「正本OSファイルの更新」の節の1文。リポジトリの外の、出先の入口の設定（12/15 に当て済み）。
- 決定（文面は本文を正とする）：
  - 正本を直すときは、手元の複製ではなく、常設の作業ツリー `~\検証_承認後実行\wt_mf`（枝 `mf-work`）で直す。枝は消さない。
  - 始めに、作業ツリーに変更が無く、基点が origin/main と同じかを読む。ずれていれば、早送りで取り直す。
  - main へは `mf-work:main` の早送りの push だけで入れる。force は付けない。断られたら、直さずに止める。
  - 出先の入口の設定に、作業ツリーを読むだけの git の文（完全一致）を allow に、作業ツリーの係・スキル・道具・フック・`.git` への Edit・Write の道具での書き込みを deny に足した。文と規則の全文は、入口の設定と実施記録（`drafts\_やりとり\MFから_20261215_Bの道の実施記録.md`）にある。
- 理由：手元の複製で正本を直すと、読むだけの git にも毎回確認が出ていた。作業ツリーを読む文を完全一致で許すと、確認が、変える操作（add・commit・push）に絞られる。12/15 の実務A は、確認3回で main に入った。
- 残る確かめ：
  - 境界の対照のうち、範囲の外への書き込みと読み、本体への書き込みは、確認が出て拒否された。
  - 入口のフォルダへの書き込みは、取り直しの回で確認が出て拒否し、ファイルは出来なかった（作業フォルダの外として出た確認。はじめの回で出来た空のファイルは残してある）。
  - 測る版は、まとめ役が 13:38 に 2.1.346 と決め、その回の会話の記録に出た版で確かめた。常設の作業ツリーが、本体の作業中の変更から独立しているかは、まだ確かめていない。
  - 出先の入口の設定の差し替えを、業務基盤の git に記録し控えを取り直すこと（E2）は未了。別の承認のあとに行う。
- 決めていないこと：
  - push のあと、手元の複製の main を origin に合わせることを、MF に任せるか。
  - 作業ツリーでは、係・スキル・道具（`.claude`・`scripts`・`.githooks`）を直せない。正本OS と係・スキルを1つの commit で直す仕事（DEC-055 のような）を、どこで直すか。
  - 版が上がったときに、測り直すか。
- 変えていないもの：無人の席（予約・Hermes）が commit・push をしない決まり。正本OSの build の決まり（流す場所を書き添えるだけ）。
- 外す・見直す目安：
  - 版が上がって、読むだけの文に確認が出るようになったとき（その版で測り直す）。
  - 取り直しの手間が、作業ツリーで減った手間より重くなったとき。
  - 手元の複製のずれで、古い指示書・正本を読んだ仕事が出たとき。
  - そのときは AI が外す・直す案を出し、小林さんが決める。
- 決める人：小林さん（AIは外す・直す案を出す）
- 見直す時：1/29 の見直し（ほかの試行と同じ日）
- 戻し方：DEC-058 と同じ commit なので、この commit を戻すと両方が戻る。この決まりだけ戻すときは、この DEC と CLAUDE.md の段落の前半だけを戻す commit を作る。入口の設定は、業務基盤の git に記録したあと（E2）はその履歴で戻し、作業ツリーの文の allow・deny だけを外して、入口を立て直す。作業ツリーは戻しても残る（消すときは別に伺う）。
- 追記（2026-12-16。この追記への承認：2026-12-16 6:14、小林さん「さっきのも意図とあってるOK」）：「決めていないこと」の3つとも決まった（2つは 2026-12-15、1つは 2026-12-16）。
  - 手元の複製：push のあと、手元の複製の main を公開側に早送りで合わせることを、MF に任せる。枝が main でないとき、未保存の変更があるとき、早送りにならないときは、直さずに止める。合わせるときは確認が1回出る（実務の確認とは別に数える）。
    - 経緯：12/15 20:02 小林さん「MFに任せる どっちみち合わせるもんね」。同じ日に1回合わせ、手元の指示書に DEC-057・DEC-058 の段落が入ったことを読み戻した。
  - 測る版：測る版の決め方と、版が変わったときの扱いを、まとめ役に任せる。まとめ役は、頼みの頭に測る版を書く。入口を立て直して版が変わっていたら、仕事の前に境界を確かめ直し、あとで小林さんに知らせる。期待と違えば止めて伺う。この扱いは、任せた時より後の仕事に当てる。
    - 経緯：12/15 20:13 小林さん「いいよ」。
  - 係・スキルの直し：入口の設定は変えない。小林さんが机にいるときに、机で開いた会話で、差分をまとめて見てから直す。
    - 経緯：12/15 の夜、係とスキルの中の言葉の直し（10か所）が、作業ツリーの拒否の規則に当たって入口の席からは直せなかった。12/16 6:12 小林さん「OK」、6:14「さっきのも意図とあってるOK」。調べは `_やりとり\Dotから_20261215_係とスキルだけを確認つきで直せる設定の形.md`。

### DEC-058｜出先の入口では、ファイルを消す・動かす基本の命令に確認を出す（試行）

- 日付：2026-12-15
- 状態：試行（1/29 に、続けるか・確定にするかを小林さんが決める）。この決まりへの承認：2026-12-15 19:21、小林さん「確定の文４つを正本に入れてください」
- 経緯（この決まりそのものへの承認ではない）：
  - 12/15 の境界の対照で、今の版の「編集を承認」のモードでは、作業の場所と `検証_承認後実行` の直下で、削除の命令が確認なしで通った。
  - 17:12 小林さん「よい」：入口の設定に、削除と移動の ask の5行を足す差し替え。
- 対象：出先の入口から開いた MF の対話の席。リポジトリの外の、出先の入口の設定の ask。`CLAUDE.md`「AIどうしの協働」の節の末尾に足す段落の後半（消す・動かすの文）。
- 決定：出先の入口の設定の ask に、ファイルを消す・動かす命令（PowerShell の Remove-Item・Move-Item、Bash の rm・rmdir・mv）を足し、確認を経てから行う形にする。ふつうの呼び方を確認に戻すもので、安全の境界そのものではない。ほかの形（上書きの複写・名前の変更・別の呼び方・許した道具の中からの削除）は対象外。
- 理由：前の版の会話では、削除の命令で始まる14回で、確認なしに通った回は無かった（命令の形が違うので、版だけが理由とは言い切れない）。今の版では通った。消したものは戻しにくいので、確認を経る形に戻す。
- 確かめたこと（12/15、版 2.1.346。17:13 差し替え、18:51 入口の立て直し、18:52〜18:56）：次の5件は、どれも ask の規則で確認が出て、拒否し、対象は残った。記録の行と判定は実施記録にある。
  - `検証_承認後実行` の直下のファイルの Remove-Item。
  - 時刻の表示と Remove-Item を `;` でつないだ形（時刻の表示も流れなかった）。
  - Move-Item（元の名前のまま、行き先は出来なかった）。
  - Remove-Item の別名 `ri`。
  - Bash の `rm`。
- 確かめていないこと：rmdir・mv、`|` でつないだ形、`_やりとり`・本体・`projects` の中の削除、承認したときに実行されること、この ask が、ほかの設定の層の明示の allow より先に効くか。
- 対象外：許した道具（python の実行）の中からの削除は、この確認の対象外。扱いは別に決める。
- 外す・見直す目安：
  - 版は入口の立て直しで黙って上がる。立て直したあとの最初の会話で、MF が記録の版を読み、前と違えば、まとめ役が試しのファイル1つで、削除に確認が出るかを確かめる。出なければ止めて、記録に残す。
  - 削除の確認が、実務の手間として重くなったとき。
  - 削除の守りが、別の形（フックなど）で担保されたとき。
  - そのときは AI が外す・直す案を出し、小林さんが決める。
- 決める人：小林さん（AIは外す・直す案を出す）
- 見直す時：1/29 の見直し（ほかの試行と同じ日）
- 戻し方：入口の設定から ask の5行を外した版（ask を当てる前の49行の版。E2 のあとは業務基盤の git の履歴、それまでは `控え\入口の設定_backup_20261215_6本.json`）に戻して、入口を立て直す。CLAUDE.md の段落の後半を外す。DEC-057 と同じ commit なので、この決まりだけ戻すときは、この DEC と段落の後半だけを戻す commit を作る。

### DEC-059｜出先の入口では、部品庫の道具を python で流すときも確認を出す（試行）

- 日付：2026-12-15
- 状態：試行（1/29 に、続けるか・確定にするかを小林さんが決める）。この決まりへの承認：2026-12-16 6:14、小林さん「さっきのも意図とあってるOK」（まとめ役が 6:13 に、決定の文と対象をチャットに載せて伺った答え）
- 経緯（この決まりそのものへの承認ではない）：
  - DEC-058 で、許した道具（python の実行）の中からの削除は対象外とし、扱いは別に決めるとした。
  - 12/15 の当てる前の確かめで、入口の設定の allow にある部品庫の python の行が、確認なしで流れることを確かめた（記録は実施記録）。
  - 20:16 小林さん「よい」：入口の設定の ask に、部品庫の python の1行を足す差し替え。
- 対象：出先の入口から開いた MF の対話の席。リポジトリの外の、出先の入口の設定の ask。机で開く会話は対象にしない。
- 決定：出先の入口の設定の ask に、allow と同じ文の部品庫の python の1行を足し、入口の席では部品庫の道具を流すたびに確認を経る形にする。allow の行は残す（ask が先に効く）。ふつうの呼び方を確認に戻すもので、安全の境界そのものではない。
- 理由：許した python の行は、確認なしで流れていた。python の中からは、DEC-058 の確認を経ずにファイルを変えられる。入口の設定の1行だけで閉じられ、机の会話の設定は変えずに済む。
- 引き換え：入口の席では、部品庫の道具（通常の制作を含む）も毎回確認になる。
- 確かめたこと（12/15、版 2.1.346。20:23 差し替え、20:44 入口の立て直し、20:45〜20:48）：
  - 当てる前（54行の版）は、試しの脚本が確認なしで流れた。
  - 当てたあと、同じ文の試しの脚本と、部品庫の道具の使い方の表示の2件は、どちらも ask の規則で確認が出て、拒否し、流れなかった。
  - 入口の設定の ask は、ほかの設定の層にある同じ allow より先に効いた。
  - 記録の行と判定は実施記録（`drafts\_やりとり\MFから_20261215_Bの道の実施記録.md`）にある。
- 確かめていないこと：承認したときに流れること、文の形を変えた呼び方・別の呼び方、机の会話（対象外）。
- 変えていないもの：机で開く会話の設定（同じ allow が残る）。入口の設定の allow の行。
- 外す・見直す目安：
  - 部品庫の通常の制作で、確認が実務の手間として重くなったとき。
  - 許す側を絞る、フックなど、別の形で担保されたとき。
  - 版が上がったとき（DEC-057 の追記「測る版」の扱いで、まとめ役が確かめ直す）。
  - そのときは AI が外す・直す案を出し、小林さんが決める。
- 決める人：小林さん（AIは外す・直す案を出す）
- 見直す時：1/29 の見直し（ほかの試行と同じ日）
- 戻し方：入口の設定から ask の1行を外した版（54行。E2 のあとは業務基盤の git の履歴、それまでは控えの `入口の設定_backup_20261215_削除にask.json`）に戻して、入口を立て直す。DEC-057 の追記と同じ commit に入れたときは、この DEC だけを戻す commit を作る。
- 追記（2026-12-19。この追記への承認：2026-12-19 16:59、小林さん「試してダメならまたちがうやり方を試せばいいのでやってみよう」。まとめ役の頼み `drafts\_やりとり\Claudeチャットから_20261219_MFへ_控えと写しをpythonの中で_直し36_案内1枚.md`）：提案書フォルダの作り直しでは、控えと作り方の写しを作り方のpythonの中で行う（例外・試行。2026-12-19小林さん承認。新しいファイルを作るだけ。1/29の見直しで一緒に見る）。
  - 経緯：12/19 の提案書の直しで入口の席が止まったのは、部品庫の python ではなく、控えと写しの `cp`・`Copy-Item`（DEC-058 の ask）だった（`drafts\_やりとり\MFから_20261219_入口の設定に1行_結果.md`）。
  - 範囲：`grow3-knowledge_workspace\研修開発\提案書\` の中だけ。消す・動かす・控えの上書きはしない。名前が重なったら末尾に番号を足す（作り方の脚本は、新しいファイルとして開けないときは止まる）。入口の設定は変えていない。
- 追記（2026-12-24。この追記への承認：2026-12-24 11:33、小林さん「2.3.5.7はそれで」（まとめ役（Claudeチャット）との会話。7番は、返事待ちの一覧 `drafts\_やりとり\事業継続力向上診断_目的と進み具合_20261224.md` の「DEC-059の追記」）。案と引き換えは `drafts\_やりとり\MFから_20261223_今夜の確認の出どころと減らす案.md` の一覧の1）：事業継続力向上診断のフォルダでも、版を一時領域へ写すことと、出来た物を新しい名前で置くことは、作り方のpythonの中で行う（例外・試行。新しいファイルを作るだけ。1/29の見直しで一緒に見る）。
  - 経緯：12/23 に小林さんが押した確認は132回。この2つを作り方のpythonの中で行えば、28回分減ると見積もった。
  - 範囲：`Dropbox\00_事業資産\03_知識・研究\事業継続力向上診断\` の版を会話の一時領域へ写すことと、その作り方で出来た物を同じフォルダへ新しい名前で置くことだけ。消す・動かす・上書きはしない。置くときは新しいファイルとしてだけ開き、同じ名前があれば止まる（PowerPoint・Excel などからは一時領域に保存し、そこから置く）。旧版への移動は、今までどおり DEC-058 の命令で確認を経る。入口の設定は変えていない。
  - 引き換え：置く場所を間違えても、押す前に気づけない。