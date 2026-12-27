# claude-usage の詳細

## 通常の呼び出し

### Claude Code CLI（非対話実行）

- 基本形は `claude -p "指示"`（`--print` も同じ）。標準入力も読むので `cat file | claude -p "指示"` の形で渡せる［D-claude-code-headless、D-claude-code-cli-reference］
- 成功は終了コード0、失敗は0以外。不正なフラグは実行前に標準エラーへ出る。認証なしのような実行中の失敗の一部は、結果として標準出力へ出る［A-2026-12-17-63］
- 標準入力は10MBまで。超えるとエラーで終了するので、内容をファイルに書いてパスを指示に書く［D-claude-code-headless］
- `-p` と併用できないフラグがある。`--bg` は拒否される。`--cloud` も、作業の説明を付けると拒否される［A-2026-11-24-39、D-claude-code-cli-reference］
- `--output-format` は `text`（既定）・`json`・`stream-json` の3つ［D-claude-code-headless］
- `json` は結果本文が `result`、セッションIDが `session_id`、概算費用が `total_cost_usd` に入る［D-claude-code-headless］
- 結果を Claude の答えとして扱う前に `is_error` を確かめる。サインインの失敗やレート制限のような API エラーで実行が終わると `is_error` は `true` で、`subtype` は `"success"` のまま［A-2026-12-18-32］
- `stream-json` で逐次受け取るときは `--verbose` と `--include-partial-messages` を付ける。`result` メッセージは `type` で探す（タスク通知のように、`result` の後に続いて別のターンを始めるメッセージがあるため）。成功の `result` に最終の本文・費用の累計・セッション情報が入る［A-2026-11-25-1］
- `--bare` は、フック・スキル・カスタムコマンド・サブエージェント・MCPサーバー・自動メモリ・CLAUDE.md の自動読み込みを省く［A-2026-12-04-6、A-2026-12-04-7、A-2026-12-04-9、A-2026-12-04-15］
- `-p`・Agent SDK の初回起動で取得するプラグインは、後の起動か SDK の再読み込みまで読み込まれないことがある〔v2.1.335以降〕［A-2026-12-02-35］
- Agent SDK とクラウドセッションでは、`BASH_DEFAULT_BACKGROUND_TIMEOUT_MS` でバックグラウンドのシェルコマンドの既定の時間制限を延ばせる（前景の時間制限は変わらない）〔v2.1.336以降〕［A-2026-12-03-14］
- `--bare` で Anthropic API を使う認証は、環境変数 `ANTHROPIC_API_KEY` か、`--settings` で渡す `apiKeyHelper`。claude.ai のログイン・Console のログイン・`CLAUDE_CODE_OAUTH_TOKEN` は使われない［A-2026-12-11-8］
- `--bare` で使えるツールは Bash・ファイル読み取り・ファイル編集。必要な文脈は `--append-system-prompt`・`--settings`・`--mcp-config`・`--agents`・`--plugin-dir` で渡す［D-claude-code-headless］
- `--bare` ではフックが動かない。`--settings` で渡したフック、フラグで読み込むプラグインのフック、Agent SDK のフックのコールバックも動かない。これらのフックが要る実行には使わない［A-2026-11-29-1、D-claude-code-best-practices］
- `--bare` はフックの要らないスクリプト・SDKからの呼び出しで推奨されるモードで、将来の版で `-p` の既定になる予定［A-2026-11-29-1］
- `--bare` でも設定ファイルとその権限ルールは読まれる。`~/.claude/settings.json` のフックと、プロジェクトの `.mcp.json` のMCPサーバーは動かない［A-2026-11-20-8］
- `--bare` なしの `-p` は、信頼確認のダイアログを出さずに、作業フォルダの `.claude/settings.json` のフックと `.mcp.json` のサーバーを読み込む［D-claude-code-headless］
- 止めどころは `--max-turns <回数>` と `--max-budget-usd <金額>`（どちらも `-p` 専用）。金額は概算で、上限を超えることがある［D-claude-code-cli-reference、D-claude-code-best-practices］
- `-p` でスキルやカスタムコマンドを実行するときは、指示文を `/スキル名` で始める。`/login` など端末専用の組み込みコマンドは使えない［A-2026-12-06-1、D-claude-code-headless］
- 非対話実行のページに、MCPサーバーが出すスキルには対応しないとの記載がある［A-2026-11-25-1］
- バックグラウンド作業が残っていると、`-p` は終了せず待つ。既定では Claude の直近のターンから10分で、残りのバックグラウンド作業を止め、途中の結果を捨てる。上限は `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` にミリ秒で指定して変える（`0` で上限なし）。自分で間隔を決める `/loop` の起こし直しが待機中か、主会話が起こしたバックグラウンドコマンドが実行中の間は、この10分を過ぎても続く［A-2026-12-24-5］
- 既定の `--input-format text` では、Claude が予約した `/loop` の起こし直しを、ループが終わるまで待つ（10分を過ぎても）。ほかのバックグラウンド作業にも上限を掛けるときは、`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` を明示する（例：`600000` で10分）［A-2026-12-24-5］
- `claude -p` が終了コード0で終わったのに、背景のサブエージェントの作業が答えに入っていないときは、標準エラーに `Background tasks still running` で始まる行がないか見る。その行は、背景作業を待つ10分の上限に達して、行が挙げる作業を止めた印。長く待たせるには `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` を上げる（例：`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=1800000` で30分）［A-2026-12-21-9］
- `--input-format stream-json` を使うプログラムが標準入力と標準出力の両方を閉じると、バックグラウンドのコマンドと Monitor の監視が `Nothing reads the output any more` を標準エラーに出して止まりうる。完了させるには、実行が終了するまで標準出力を読み続ける［A-2026-12-06-1］
- `--max-budget-usd` の上限に達すると、残りのバックグラウンド作業は待たずに止められる［A-2026-12-06-1］
- 時間制限が10分を超えるコマンドが `claude -p`・Agent SDK・クラウドセッションで途中で止められるときは、v2.1.346 以降へ更新する［A-2026-12-11-16］
- v2.1.347 で、ゲートウェイやクラウドのプロキシが新しいベータヘッダーを403で拒否して新しいモデルの全メッセージが失敗するときや、短いネットワーク断の後に一部の HTTP MCP サーバーのツールが消えるときは、v2.1.348 以降へ更新する［A-2026-12-15-11］
- `~/.claude.json` が壊れているとき、`CLAUDE_CODE_RESTORE_CONFIG_FROM_BACKUP` を設定すると、`claude -p` は終了せず直近の正常なバックアップから復元する〔v2.1.348以降〕［A-2026-12-15-11］
- SIGTERM で止めると終了コード143で、進行中のターンは未完のまま残る。ターンを終わらせたいときは SIGINT を先に送る［D-claude-code-headless］
- セッションを保存しないときは `--no-session-persistence`（`-p` 専用。再開できなくなる）［D-claude-code-cli-reference］
- `claude auth login` は、claude.ai のログインを保存できなかったとき、終了コード1で終わり、確かめる点（残っているロックファイル、ディスクの空きなど）を出す［A-2026-11-24-52］
- `claude auth status` はJSONで認証状態を返し、ログインしていれば終了コード0、していなければ1。`loginExpiresAt` は保存済みログインの有効期限の見込み日か `null`〔v2.1.318以降〕［A-2026-11-20-9］
- `claude -p` は、別のアカウント・別のAPIキーで作ったセッションの続きでは、実行の前に止まる（段階的に適用中）。続けるときは `--allow-account-switch` を付けるか `CLAUDE_CODE_DISABLE_ACCOUNT_DIALOG=1` を設定する〔v2.1.341以降〕。止まるときのメッセージは `This session was started with` で始まる［A-2026-12-09-23、A-2026-12-12-17］
- `claude -p` は、Claude のサブスクリプション（契約プラン）で使ったチャットを Console の APIキーで続けようとすると、実行の前に止まる。続けるときは `--fork-session` か `--allow-account-switch` を付ける〔v2.1.348以降〕［A-2026-12-15-11］
- 無人実行の前に決めること：完了の条件、自分で確認する手段、触ってよい範囲、止める条件、結果の行き先と承認者［D-claude-code-best-practices］

### Claude API（Messages API）

- 最小のリクエストは `/v1/messages` へのPOSTで、本文に `model`・`max_tokens`・`messages`（`role` と `content` の配列）を送る［D-platform-working-with-messages］
- APIキーは `Authorization: Bearer <キー>` か旧式の `x-api-key` ヘッダーのどちらか片方で送る。ほかに `anthropic-version`・`content-type: application/json` を送る［A-2026-12-01-2、D-platform-working-with-messages］
- 組織スコープのキーは、Claude API の各リクエストに `anthropic-workspace-id` ヘッダーが必須（ないと400 `invalid_request_error`）。1つのワークスペースに限ったキーでは省ける（付けるならそのキー自身のワークスペース）［A-2026-12-01-2］
- Rust から呼ぶ公式 SDK（公開ベータ）は `cargo add anthropic` で入れる。型付きのリクエストと応答、ストリーミング、構造化出力、再試行などに対応する。1.0 までは、マイナー版でも破壊的変更が入りうる［A-2026-12-16-37］
- Rust SDK の公式の例では、クライアントは `Client::from_env()?`、リクエストは `MessageCreateParams::builder()` に `.model(...)`・`.max_tokens(...)`・`.messages(...)` をつないで `.build()` で作る（`system`・`thinking`・`output_config` も同じ builder につなぐ）［A-2026-12-18-37］
- APIキーの有効期限は作成時に選び、後から変えられない。失効したキーのリクエストは401 `authentication_error` になる。再び有効にはできないので、新しいキーを作る［A-2026-07-08-4、A-2026-12-01-2］
- `anthropic-version` ヘッダーは必須。SDK は自動で付ける。最新は `2026-10-21` で、最新版の利用が推奨されている［D-platform-api-versioning］
- APIバージョンの履歴は `2026-10-21`・`2023-06-01`・`2023-01-01`［D-platform-api-versioning］
- `2026-10-21` では、assistant メッセージ直下の `document` ブロック、user メッセージの `text` ブロックに付けた空でない `citations`、`temperature`・`top_p`・`top_k` が400になる［D-platform-api-versioning］
- Messages API は状態を持たない。毎回、会話履歴の全体を送る［D-platform-working-with-messages］
- ベータの message threads を使うと、後続のリクエストは新しいメッセージだけを送れる。スレッドは短命で保証がないので、アプリ側でも会話全体を持つ。APIが保存した最後の応答から5分で失効する前提で組み、最後の利用から1時間以内に削除される［A-2026-12-04-19］
- システムプロンプトは最上位の `system` に書く。会話の途中で足す指示は、user ターンの直後に `"role": "system"` のメッセージとして入れ、以後のリクエストにも残す（先頭には置けない。対応モデルは Fable 5.2・Opus 5.5・Sonnet 5.5・Haiku 5.5 など。最上位の `system` と同じ権限で、それより前のプロンプトキャッシュは無効にならない）［D-platform-working-with-messages、A-2026-12-19-20］
- Claude API・Claude Console・claude.ai の TLS 証明書は P-384 鍵に変わる。多くのクライアントは変更不要。TLS 1.2 で P-384 に対応しないクライアントやプロキシは、TLS 1.3（推奨）か P-384 を有効にする。将来 Claude API は TLS 1.3 を必須にする。証明書をピン留めしているときはピンを確かめる［A-2026-12-18-38］
- MCP コネクタは、ベータヘッダー `mcp-client-2026-11-21` を付けると、MCP ツールが返す画像を Claude に渡し、応答の `mcp_tool_result` ブロックにも画像を含める（ベータ）［A-2026-12-18-39］
- 応答の終わり方は `stop_reason` で判定する（`end_turn`・`max_tokens`・`refusal` など）。`refusal` には `stop_details` が付く［D-platform-working-with-messages］
- SDKでエラーの原因ごとに処理を分けるときは、SDKを最新版へ更新する。APIのエラーにはエラーコード・メッセージ・詳細が付き、コードごとに専用の例外クラス（Go では定数）がある。例：月の上限に達したときの `enforced_spend_limit_reached`（HTTP 429）は `EnforcedSpendLimitReachedError`（Python・Ruby）［A-2026-11-04-1、A-2026-11-26-1］
- 429 の分岐を先に置くと `enforced_spend_limit_reached` も拾う。範囲の狭い分岐を先に書く［A-2026-11-26-1］
- ストリームが始まった後のエラーは、HTTP 200 の後にエラーイベントで届き、SDKは再試行しない。HTTPの状態ではなく `error.type`（例：`overloaded_error`）かエラーコードで判定する［A-2026-11-26-1］

## モデルの選び方

### 現行モデル（API）

- `claude-fable-5-2`：難しい推論と長時間のエージェント作業向け。思考は常時オン（adaptive）、effort の既定は `high`［D-platform-models-overview］
- `claude-opus-5-6`：長時間のエージェント型コーディングと知識労働向け。思考は常時オン（adaptive）、effort の既定は `medium`。30日のデータ保持が要る（ZDR の組織は適格なときだけ）。満たさないClaude API のリクエストは400［A-2026-12-22-75、A-2026-12-22-55、A-2026-12-21-23、A-2026-12-21-22］
- `claude-opus-5-5`：`claude-opus-5-6` の前の版。30日のデータ保持の要件はない。移行ガイドと更新点のページは削除され、5.6 のページに移った［A-2026-12-22-56、A-2026-12-22-64、A-2026-12-22-65］
- `claude-sonnet-5-6`：速さと賢さの釣り合いがよい。思考は常時オン（adaptive）、effort の既定は `medium`（`claude-sonnet-5-5` は `high`）。高い effort が要るときは明示する［A-2026-12-22-75、A-2026-12-22-58、A-2026-12-21-20、A-2026-12-21-19］
- `claude-sonnet-5-5`：`claude-sonnet-5-6` の前の版。思考は adaptive、effort の既定は `high`。移行ガイドと更新点のページは削除され、5.6 のページに移った［A-2026-12-22-59、A-2026-12-22-66、A-2026-12-22-67］
- `claude-haiku-5-5`：分類・抽出・振り分けなど大量で低遅延の処理向け。思考は adaptive、effort の既定は `medium`［D-platform-models-overview］
- 4モデルとも入力上限は100万トークン、出力上限は12.8万トークン［A-2026-12-22-75］
- モデルIDはすべて固定の版（4.6世代以降の日付なしIDも同じ）。新しい版は新しいIDで出る［D-platform-models-overview］
- `claude-mythos-5-2` は、Anthropic の検証プログラムで認められた組織だけが使える［D-platform-choosing-a-model、D-platform-fable-5-2-migration］
- 選び方は2通り。安く速く始めるなら `claude-haiku-5-5` から試して不足があれば上げる。能力優先なら `claude-opus-5-6` から始め、`xhigh`・`max` でも足りなければ `claude-fable-5-2` へ移る［A-2026-12-22-76、A-2026-12-22-75］
- effort の調整は、モデルを替えるより効くことが多い［D-platform-choosing-a-model］
- 多くの用途は `claude-opus-5-6` から始める。`claude-sonnet-5-6` を最初の候補にするのは、範囲の明確なコーディング・エージェント・企業向けの作業（バグ修正、対象を絞ったコード生成など）［A-2026-12-22-76、A-2026-12-11-15］
- ZDR の契約がある組織は、モデルを選ぶ前に、そのモデルのデータ保持の要件（`claude-opus-5-6`・`claude-fable-5-2` など）を確かめる［A-2026-12-22-76、A-2026-12-22-75］
- モデル別のプロンプトの手引き（Prompting Claude Opus 5.6、Prompting Claude Sonnet 5.6）がある。Opus 5.6 の手引きは 5.5 との違い（effort、調べ物と長いエージェント作業、進捗の知らせ、書き物の詳しさ・長さ、安全装置による拒否）を扱う。Sonnet 5.6 の手引きは effort、思考を減らすこと、頼んでいない変更、コンピューター操作、進捗と報告、システムプロンプトの決まり、形式の指示、安全装置による拒否を扱う［A-2026-12-22-7、A-2026-12-22-8、A-2026-12-22-79］
- 利用できる各モデルの上限や機能は Models API で取得できる［D-platform-models-overview］
- `capabilities.async_tools.supported` が `false` のモデルへ、`wait_20261101` ツールか `status: "running"` の `tool_result` を含むリクエストを送ると400。`true` でも、非同期にできない呼び出しや、HIPAA 対応を有効にした組織では拒否されることがある［A-2026-12-10-105］

### Claude Code でのモデルと effort

- `--model` には別名かモデルIDを渡す。別名は `fable`・`opus`・`sonnet`・`haiku`・`best`（`opus` と同じ）・`opusplan`（計画は `opus`、実行は `sonnet`）・`default`（上書きを消す）［D-claude-code-model-config］
- 別名の使い分け：`opus` はほとんどのコーディングや複雑な複数段階の作業で推奨される出発点、`sonnet` は軽めで範囲の明確な作業向け［A-2026-12-11-13］
- 別名は推奨版を指し、時間とともに変わる。固定するときはモデルID（例：`claude-opus-5-5`）を渡す［D-claude-code-model-config］
- `opus`・`sonnet` は多くのプランと接続先で Opus 5.6・Sonnet 5.6 を指す〔v2.1.354以降〕。`haiku` は Anthropic API では Haiku 5.5、Claude Platform on AWS・Bedrock・Google Cloud・Foundry では Haiku 4.5。Enterprise プランでは管理者が許可するまで 5.6 は使えず、既定は Opus 5.5 のまま［A-2026-12-22-73、A-2026-12-21-24］
- アカウントに保存した Opus 5.5・Sonnet 5.5 の選択は 5.6 へ移る（設定ファイルのモデルIDは変わらない）。戻すには `/model claude-opus-5-5`。5.5 用に保存した effort・圧縮の窓は 5.6 に引き継がれないので、`/effort`・`/autocompact` で指定し直す［A-2026-12-21-24］
- 既定の Opus は、ZDR が確認済みでない組織では30日のデータ保持が要る。Opus 5.5 に留めるには環境変数 `ANTHROPIC_DEFAULT_OPUS_MODEL` を設定する［A-2026-12-21-24］
- Google Cloud の Agent Platform と多くの Bedrock リージョンでは、`opus`・`sonnet` が 5.6 に変わる。割り当て（quota）がないとリクエストが失敗するか止まるので、`ANTHROPIC_DEFAULT_OPUS_MODEL`・`ANTHROPIC_DEFAULT_SONNET_MODEL` を設定する。Bedrock の EU・日本・オーストラリアは、5.6 のプロファイルがない間は古い Opus・Sonnet のまま。Foundry の既定は Sonnet 5.6 で、`claude-sonnet-5-6` をデプロイするか `ANTHROPIC_DEFAULT_SONNET_MODEL` に使えるモデルを設定する［A-2026-12-21-24］
- fast mode をオンにした新しいセッション（端末・VS Code）は、5.6 が fast で動かない環境では Opus 5.5 のまま。5.6 に替えるにはモデルメニューで Opus 5.6 を選ぶ［A-2026-12-21-24］
- `sonnet[1m]` は、`sonnet` が Sonnet 4.6 に解決されるときだけ100万トークンの窓にする。Sonnet 5 以降は標準で100万トークンの窓を持つので効果はない［A-2026-12-22-73］
- `opus`・`sonnet` が100万トークンの窓を既定で持たない環境で両方に窓を求めるときは、モデルを `opusplan[1m]` にする［A-2026-11-20-6］
- モデル指定の優先順は、セッション中の `/model`、起動時の `--model`、環境変数 `ANTHROPIC_MODEL`、設定ファイルの `model`、`ANTHROPIC_DEFAULT_MODEL` の順［D-claude-code-model-config］
- `--model` と `ANTHROPIC_MODEL` は、起動したそのセッションだけに効く［D-claude-code-model-config］
- Pro・Max・Ultra プランでは、2026年12月17日に Sonnet 4.6 がモデル一覧から外れ、`/model` で選べない。使い続けるには `claude --model claude-sonnet-4-6`（100万トークンの窓は `claude --model 'claude-sonnet-4-6[1m]'`）で起動する。ユーザー設定に Sonnet 4.6 を保存していた場合、Claude Code が設定を `sonnet` の別名に変えることがあり、端末の次の起動で `Your default is now Sonnet 5.5, as 4.6 left the model list` のような通知が出る［A-2026-12-21-11］
- 保存したログインがない端末（CI ランナーなど）で `claude setup-token` のトークンを使うと、既定のモデルは Sonnet 5.5 になる。ほかのモデルを使うときは指定する［A-2026-12-17-71］
- 必要バージョン：Opus 5.6・Sonnet 5.6 は v2.1.354 以降、Sonnet 5.5 は v2.1.284 以降、Opus 5.5 は v2.1.280 以降、Haiku 5.5 は v2.1.293 以降［A-2026-12-22-73、D-claude-code-model-config］
- `--effort` は `low`・`medium`・`high`・`xhigh`・`max`・`ultracode`。使える段階はモデルによる。対応しない段階を指定すると、それ以下で対応する最高の段階になる［D-claude-code-cli-reference、D-claude-code-model-config］
- 対話セッションのプロンプト入力で、`Shift+Up`・`Shift+Down`（または `Ctrl+X =`・`Ctrl+X -`）を押すと、effort を1段階上げ下げできる（そのセッションだけ）。Claude のサブスクリプション・APIキーでは v2.1.311 以降（`Ctrl+X` は v2.1.323 以降）で、機能フラグの取得が要る。クラウドプロバイダーでは v2.1.354 以降で、Fable 5.1 以降か 5.5 以降の Opus・Sonnet・Haiku が対象。Claude apps gateway では使えない。「Change effort level?」で確定すると、次の応答がプロンプトキャッシュの失効で遅く高くなりうる。止めるには `chat:increaseEffort`・`chat:decreaseEffort` のキー割り当てをすべて外す［A-2026-12-23-43］
- `--effort ultracode` は `xhigh` に加えてワークフローの自動編成をオンにする〔v2.1.203以降〕［D-claude-code-model-config］
- Claude Code での effort の既定は、Fable 5.2・Opus 5.5 以降・Sonnet 5.5 以降・Haiku 5.5 が `medium`（APIの既定とは別）［A-2026-12-22-73、A-2026-12-21-24］
- effort の決まり方は、環境変数 `CLAUDE_CODE_EFFORT_LEVEL`、セッション中の指定（`/effort` など）、`--effort`、設定ファイル、モデルの既定の順［D-claude-code-model-config］
- 設定ファイルの `effortLevel` に書けるのは `low`・`medium`・`high`・`xhigh`（`max` は書けない）［D-claude-code-model-config］
- 段階の目安：`low` は結果を毎回見る軽い作業、`medium` は範囲が明確な日常の開発、`high` は検証や境界条件が効く作業、`max` は任せきりの難問（考えすぎることがあるので試してから使う）［D-claude-code-model-config］
- 圧縮の窓の大きさ（`CLAUDE_CODE_AUTO_COMPACT_WINDOW`）は100K トークン以上の数で指定する（例：`200000`）。値を引用した警告が出たら、そのセッションは指定どおりの値を使っていないので、数を指定し直す。`200k`・`1M` の書き方は v2.1.304 以降［A-2026-11-19-14］
- `--fallback-model sonnet,haiku` のように渡すと、主モデルが混雑・利用不可のときに順に切り替える［D-claude-code-cli-reference］
- 自動のモデル切り替えの切り替え先は、許可されたモデルか既定のモデルだけ［A-2026-12-18-36］
- 指定したモデルがアカウントで使えず Anthropic API・Amazon Bedrock・Google Cloud の Agent Platform・Microsoft Foundry に拒否されると、フォールバックのモデル列がなくても Claude Code は別のモデルで再試行し、`Switched to <fallback> because <model> is not available` と出る。使えるモデルは `/model` で選ぶ［A-2026-12-18-36］
- 認証・レート制限・リクエストサイズ・通信のエラーと、組織のポリシー確認による拒否では、モデルは切り替わらない。LLMゲートウェイが独自の文言で 400・402 を返したときは切り替わりうる［A-2026-12-18-36］
- `API Error: 400 Invalid effort level` が出たら v2.1.314 以降へ更新して再起動する。直らなければ `CLAUDE_CODE_EXTRA_BODY` から `output_config.effort` のキーを消す［A-2026-11-20-15］
- 100万トークンの窓を持つ現行モデル（Fable系、Sonnet 5 以降、Haiku 5.5、Opus 4.7 以降）は、圧縮の窓が既定の `auto` だと約400K トークンで圧縮する（`-p`・SDK の実行も同じ）。システムプロンプト・ツール・指示ファイルが大きい場合や、400K を超えた会話の再開などでは、これより後になる〔v2.1.334以降〕［A-2026-12-03-10、A-2026-12-01-19］
- 端末・VS Code・デスクトップアプリ・claude.ai/code のセッションで `/autocompact <サイズ>` を実行すると、claude.ai のサブスクリプションでログインしているとき、現在のモデルの窓がクラウドセッション用にアカウントへ保存される。消すのは `/autocompact auto`。プロジェクトのスレッド内と、`CLAUDE_CODE_AUTO_COMPACT_WINDOW` を設定したセッションでは保存されず、端末・VS Code では v2.1.340 以降で機能フラグの取得がオンのことが要る［A-2026-12-10-104］
- 保存した窓を使うのは、claude.ai/code などから始めた多くのクラウドセッション（リポジトリの `.claude/settings.json` やクラウド環境の `CLAUDE_CODE_AUTO_COMPACT_WINDOW` があればそちらが優先）。プロジェクトのスレッド・クラウドの定期タスク・セルフホストのセッションは使わない［A-2026-12-10-104］
- 100万トークンまで使うときは `/autocompact 1M`。1回の起動だけなら `--autocompact 1M` の形で渡す（管理設定を含むどの設定の窓より優先し、保存値は変えない）。`CLAUDE_CODE_AUTO_COMPACT_WINDOW` が有効な値なら、このコマンド・フラグ・`autoCompactWindow` より優先する［A-2026-12-03-10］
- 考える設定をオフにできないモデルへオフの指定で送ると、Claude Code はその指定を外して送り直す。そのリクエストではモデルが思考することがある〔v2.1.334以降〕［A-2026-12-01-19］
- フォーク・フォークしたスキル・チームメイト以外のサブエージェントの effort は、`CLAUDE_CODE_EFFORT_LEVEL`、起動元サブエージェントの `effort` かそのターンだけの指定（スキルの `effort` など）、`CLAUDE_CODE_SUBAGENT_EFFORT` のうち最初に当たるものになる。どれもなければ、主会話と同じモデルではセッションの指定に従い、別のモデルではその指定は効かない［A-2026-11-20-14、A-2026-11-20-15］
- 安全装置が暗号解読（cryptanalysis）と判定したメッセージでは、モデルが自動で切り替わる。Fable 5.2 は Fable 5.1 へ、Opus 5.5 は Opus 5 へ、Opus 5.6 は Opus 5.5 へ、Sonnet 5.6 は Sonnet 5.5 へ〔v2.1.345以降〕［A-2026-12-10-110、A-2026-12-22-73］
- `--advisor <モデル>`（別名 `fable`・`opus`・`sonnet` かモデルID）は、そのセッションだけでサーバー側の advisor ツールを有効にする。advisor は非推奨で、2027年1月から止まる［A-2026-12-20-9］
- サブエージェントのモデルは、呼び出し時の `model` 指定、定義の `model`、環境変数 `CLAUDE_CODE_SUBAGENT_MODEL`、親のモデルの順で決まる［D-claude-code-sub-agents］

### モデルを替えるとき

- 替える前に、モデル別の移行ガイドで破壊的変更を確かめる［D-platform-choosing-a-model、D-platform-fable-5-2-migration］
- Opus 4.8 以前から `claude-fable-5-2` へ移ると、`thinking` を指定しないリクエストでも思考が走る。`max_tokens` を見直し、思考を減らしたいところは effort を下げる［D-platform-fable-5-2-migration］
- 別のモデルへ会話を移すと、移行先が読めない `thinking` ブロックはAPIが落とす（リクエストは成功する）［D-platform-fable-5-2-migration］
- 提供終了日を過ぎたモデルへのリクエストは失敗する。Claude API の Messages API は 404 `not_found_error` を返す。一般公開モデルの提供終了は60日以上前に非推奨のページで告知され、Claude API でそのモデルを使っている顧客にはメールも届く。クラウド経由ではメールに頼らず、自分に当たる日付をそのページで確かめる［A-2026-12-01-11、A-2026-11-26-24］
- Claude Code は Claude Opus 4.1 の提供終了の警告を出す。Bedrock では 2027年1月8日に提供終了、Vertex では 2026年9月14日に提供終了済み。`/model` で切り替える〔v2.1.353以降〕［A-2026-12-18-40］
- 非推奨のモデルは、提供終了日の前に、公式の非推奨の履歴にある推奨の置き換え先か別の現行モデルへ移す［A-2026-11-26-24］
- `claude-fable-5-2`・`claude-mythos-5-2` は30日のデータ保持が要る。保持のない組織・ワークスペースのリクエストは400 `invalid_request_error`。従来のゼロデータ保持（ZDR）契約では、Anthropic の明示の許可がない限り使えない［A-2026-11-26-25］
- `claude-opus-5-6` も30日のデータ保持が要る（適格な ZDR の組織を除く）。Legacy ZDR が `claude-opus-5-6` を覆わないときは、保持を有効にしたワークスペースへ分け、Legacy ZDR の作業を混ぜない。クラウド経由でも要件を確かめる［A-2026-12-21-22、A-2026-12-22-54、A-2026-12-22-56］
- Claude Managed Agents で `claude-fable-5-2` へ移すときの手順は、Managed Agents の移行ページの「Prepare for the new model」（エージェントを新しいモデルへ移す手順）に従う［A-2026-11-26-25、A-2026-12-20-13］
- `claude-opus-4-8` に `speed: "fast"` を付けたリクエストはエラーになる（fast mode は削除された。モデル自体は使える）。そのモデルのまま使うなら `speed` を外す。fast mode を続けるなら `claude-opus-5-5` へ移して `speed: "fast"` を残す［A-2026-11-30-9］
- `claude-opus-5-6` に `speed: "fast"` を付けたとき、fast mode が使えない提供先ではエラーになる。Google Cloud の2つの提供先（Anthropic managed・Google managed）と Claude Code の Agent Platform・Anthropic managed では使える。標準の速度で使うなら `speed` と `fast-mode-2026-02-01` ヘッダーを外す［A-2026-12-22-54、A-2026-12-21-14、A-2026-12-21-15、A-2026-12-21-24］
- Opus 5.5・Sonnet 5.5 から 5.6 へ替える前に、`system`・`tools`・過去のメッセージを書き換えていないか、`thinking` を切っていないかを確かめる。5.6 は既定で400になる［A-2026-12-21-18、A-2026-12-21-21、A-2026-12-22-54、A-2026-12-22-57］
- 5.6 の `thinking` ブロックの引き継ぎ：Sonnet 5.6 のブロックは Opus 5.6 にだけ、Opus 5.6 のブロックは他のモデルに引き継がれない（APIが落とす）。Opus 5.6 は Sonnet 5.6・Fable 5.2・Mythos 5.2・Opus 5.5 のブロックを読める。Opus 5.6 のブロックは、作ったアカウントか連携したアカウントでだけ使える［A-2026-12-22-56、A-2026-12-22-59］
- `claude-fable-5-2` は Messages API の fast mode（`speed: "fast"`）に使える。`speed: "fast"` を付けた既存のリクエストは fast mode で動きうるので、要らなければ `speed` を外す。`claude-opus-4-8` へ送るリクエスト（再試行など）には `speed` を付けない［A-2026-12-02-31］
- fast mode のリクエストが `claude-opus-4-8` にフォールバックしうるときは、そのモデルのフォールバックの項目（Fallback for fast mode requests）で、サーバー側のフォールバックと SDK のミドルウェアそれぞれで何を設定するかを確かめる［A-2026-11-30-7］
- Claude Managed Agents で `claude-opus-4-8` に `speed: "fast"` を設定したエージェントは更新する。そのモデルのまま使うなら、`speed` を除き、残したい設定を繰り返した `model` オブジェクトを送る。更新で新しいエージェントの版ができ、その版を使うには、モデルの提供終了のときと同じ切り替えをする［A-2026-11-30-8］

## 指示の書き方

- Claude は、背景を知らない優秀な新人だと考えて書く。背景の少ない同僚が読んで迷う指示は、Claude も迷う［D-platform-prompting-best-practices］
- 出力の形式と制約を具体的に書く。順番や網羅が大事な手順は番号付きで書く［D-platform-prompting-best-practices］
- 求める以上のことをしてほしいときは、推測に任せず明示して頼む［D-platform-prompting-best-practices］
- 指示には理由や背景を添える（例：「読み上げソフトで読むので省略記号を使わない」）。理由から一般化して動く［D-platform-prompting-best-practices］
- 「〜するな」より「〜する」と書く（例：「マークダウンを使うな」ではなく「流れる文章の段落で書く」）［D-platform-prompting-best-practices］
- 例は3〜5個、実際の用途に近く、偏らないものを `<example>` タグで囲んで渡す［D-platform-prompting-best-practices］
- 指示・文脈・例・入力が混ざるときは、種類ごとにXMLタグ（`<instructions>`・`<context>`・`<input>` など）で分ける［D-platform-prompting-best-practices］
- 2万トークンを超える資料は冒頭に置き、質問を末尾に置く。複数の資料は `<document>` タグで包み、`<source>` と `<document_content>` を分ける［D-platform-prompting-best-practices］
- 役割はシステムプロンプトに書く。1文でも効く［D-platform-prompting-best-practices］
- 「迷ったら〜のツールを使え」「必ず徹底的に」のような念押しは外す。現行モデルでは使いすぎ・やりすぎの原因になる［D-platform-prompting-best-practices］
- サブエージェントを使いすぎるときは、使う場面（並列・文脈の分離・独立した作業）と使わない場面を指示に書く［D-platform-prompting-best-practices］
- 思考を切っているときの段階的な推論は、答えの前に考えさせ、最終回答を `<answer>` タグに入れさせれば取り出せる。推論を `<thinking>` タグなどで書かせる指示は、モデルによっては拒否される。その場合は思考に任せ、費用や遅延が気になるときは effort を下げる［A-2026-11-22-7］
- モデル別のプロンプトの手引きがある。使うモデルの手引きを先に読む［D-platform-prompting-best-practices］
- 「作業を二重に確認して」のような念押しの検証指示や、途中の品質レビューの段を重ねない［A-2026-12-08-12］
- サブエージェントへの委任は義務にしない［A-2026-12-08-12］
- 計画の前提にしてほしい実際の時間とトークンの上限は、Claude に見えるようにする［A-2026-12-08-12］
- 無人実行では、ファイルがない・資格情報が通らない・ツールがエラーなしで失敗するといった問題を、Claude が報告できるツールを渡す［A-2026-12-08-12］
- 残りの文脈窓を自分で把握する機能（context awareness）を持つのは `claude-sonnet-4-5`（Claude API では提供終了）と `claude-haiku-4-5` だけ［A-2026-11-26-26、A-2026-11-30-5］
- `claude-fable-5-2` は、effort が `medium` 以上のとき「考えずに直接答えて」と書いても思考を止めない。その行を消して effort を下げる［D-platform-fable-5-2-migration］
- Claude Code には、リポジトリを読んでも分からないこと（会議で決めたこと、頭の中にしかない手順、必要な環境変数）だけを書く［D-claude-code-best-practices］
- 手元にある材料は説明せずに渡す（ファイルは `@パス`、コマンド出力はパイプ）［D-claude-code-best-practices］
- `think hard`・`be thorough` は普通の文として扱われ、effort を上げるキーワードではない。考える深さは effort で指定する［D-claude-code-best-practices］
- 最小限でなく作り込んだものがほしいときは、範囲（空の状態・エラー時・保存の流れなど）を具体的に書く［D-claude-code-best-practices］
- 確認手段は、テスト・ビルドの終了コード・リンター・出力の差分比較など、Claude が結果を読めるものにする。「全部通った」だけでなく、実行したコマンドと出力を報告させる［D-claude-code-best-practices］
- 構成やファイル配置の説明は書かない。リポジトリから読み取れる［D-claude-code-best-practices］
- Opus 5.6 は既定で確認を多く走らせて作業が遅くなる。日常の作業では、CLAUDE.md に「テストは1回、最後に全体を1回」のように書いて抑える。危ない変更（移行など）の確認は残す。長い作業を短くするには時間の目安（例：「約60分で」）を書く（終わる前に止まることがあるので、自分でレビューする作業向け）。ページやグラフの見直しは回数の上限を書く［A-2026-12-21-28］
- Opus 5.6 には、解くべき問題の全体と確かめる手段（点数・失敗するテスト・練習環境・超える数値）を渡し、やり方は任せる。図面やスクリーンショットは言葉にせず画像のまま渡す。変更では「印のない所は変えない」と書き、結果は新しいフォルダに出させて比べる。effort は既定の `medium` から始め、5.5 で調整した値は測り直す［A-2026-12-21-28］

## 指示ファイル・スキル

### CLAUDE.md

- 置き場所と範囲：`~/.claude/CLAUDE.md`（個人・全プロジェクト）、`./CLAUDE.md` か `./.claude/CLAUDE.md`（プロジェクト共有）、`./CLAUDE.local.md`（個人・そのプロジェクトだけ）［D-claude-code-memory］
- 作業フォルダとその上位のフォルダにある CLAUDE.md・CLAUDE.local.md は起動時にすべて読まれ、上書きではなく連結される。下位フォルダのものは、そのフォルダのファイルを読み書きしたときに読まれる［D-claude-code-memory］
- ファイルシステムのルート直下の `/CLAUDE.md` は、上位フォルダを探すときに読み飛ばされる。`/app` で起動するなら `/app/CLAUDE.md` に置く［A-2026-12-09-12］
- CLAUDE.md はシステムプロンプトではなく、その後の user メッセージとして渡される。厳密に守られる保証はない［D-claude-code-memory］
- 1ファイル200行未満を目安にする。長いと文脈を使い、守られにくくなる。4MiBを超えるファイルは読み飛ばされる［D-claude-code-memory］
- 書くのは毎回必要な事実（ビルド・テストのコマンド、決まり、「必ずXする」）。複数手順の作業はスキルへ、一部のフォルダだけの決まりは `.claude/rules/` のパス指定ルールへ移す［D-claude-code-memory、D-claude-code-best-practices］
- `paths` で範囲を絞ったルールは、Claude が `sed -i` のようなシェルコマンドで該当ファイルを変えたときは読み込まれない。その変更にも効かせたい指示は、セッション開始時に読み込まれるルールに置く。`paths` の各パターンは、ルールの基準フォルダからの相対［A-2026-12-21-10］
- 2つの指示が矛盾すると、どちらが採られるかは決まらない。古い指示・矛盾する指示は消す［D-claude-code-memory］
- `@パス` で他のファイルを取り込める（最大4段）。取り込んだファイルも一緒に読まれるので、文脈の量は減らない［D-claude-code-memory］
- 特定の時点で必ず実行させたいこと（コミット前、編集後など）はフックにする［D-claude-code-memory、D-claude-code-best-practices］
- `CLAUDE_CONFIG_DIR` を設定すると、個人の指示はそのフォルダの `CLAUDE.md` と `rules/` に置く。v2.1.347 以降は `~/.claude` の指示ファイルが読まれなくなることがある。既存の `CLAUDE.md` を読ませ続けるには `$CLAUDE_CONFIG_DIR/CLAUDE.md` に `@~/.claude/CLAUDE.md` を書く［A-2026-12-17-68］
- Windows の `@パス` の取り込みはスラッシュ区切りで書く。バックスラッシュでフォルダを区切ると読み込まれない［A-2026-12-17-68］
- 起動時に読む CLAUDE.md・ルール・取り込みが大きすぎるときの警告は、端末では `/status` に出る［A-2026-12-17-68］
- `Stop` フックで確認を強制するときは、失敗を終了コード2で返し、内容を標準エラーに出す。終了コード1などはフックの故障とみなされ、Claude はそのまま終える［A-2026-12-16-48］
- `CLAUDE_CONFIG_DIR` の値を `~` で始めない。展開されず、プロジェクトごとに別の設定フォルダになる。起動時にこの警告が出る〔v2.1.352以降〕［A-2026-12-17-75］
- 絶対に守らせる決まりの強制は deny ルールやフックで行い、CLAUDE.md には説明の平易な1文を添える（auto モードがその文を読む）［A-2026-12-16-48］
- 確実に強制するフックは `command`・`http`・`mcp_tool` の種類にする。`prompt`・`agent` のフックは別のモデルが判断するので確定的でない［A-2026-11-20-7］
- フック自体が失敗・タイムアウトしたときも操作を止めたいときは `onFailure: "block"` を足す。`mcp_tool` のフックでの指定は v2.1.328 以降［A-2026-11-20-7、A-2026-11-18-1］
- `PreToolUse` フックで標準入力のJSONを `jq` で読むスクリプトは、読めなかったときに終了コード2で呼び出しを止める。公式の例は `jq -er '.tool_input.command // ""'` で読み、失敗したら `exit 2`。コマンドがないときは空文字になり、呼び出しは止めない［A-2026-12-10-103］
- `Stop` フックが終了コード2で作業を続けさせる強制には例外がある（ブロック回数の上限、スキーマに合う構造化出力が出た場合など）［A-2026-12-11-14］
- `migrations/` の編集を `PreToolUse` フックで止めるときは、一部のシェルコマンドも止められるよう `Edit(./migrations/**)` の deny ルールを足す。`sed -i` などで変えたファイルも整形するには、作業ツリーの変更を調べるフックを足す［A-2026-12-11-14］
- フックのイベント `PreSkillShellCommand` は、スキルやコマンドが読み込まれるときのインラインのシェルコマンドを拒否できる〔v2.1.332以降〕。v2.1.331 以前では、設定ファイルにこの名前があると起動時にダイアログが開く［A-2026-11-24-52］
- ターンが中断されたときに動くフックのイベント `Interrupt` は、止めたのが人・別のセッション・システムのどれかを伝える〔v2.1.335以降〕［A-2026-12-02-35］
- `UserPromptSubmit` フックの入力の `attachments` に、指示と一緒に送った画像と文書が入る（画像はファイルパス付き）〔v2.1.348以降〕［A-2026-12-15-11］
- 自動メモリの `MEMORY.md` は、厳密に従う指示としては Claude に渡されない。厳密に守らせたい決まりは CLAUDE.md に書く〔v2.1.348以降〕［A-2026-12-15-11］
- システムプロンプトの水準で効かせたい指示は `--append-system-prompt` で渡す［D-claude-code-memory］
- プロジェクト直下の CLAUDE.md は、圧縮（compact）の後に読み直される。`paths` 付きのルールと、サブフォルダの CLAUDE.md・`.claude/rules/` は、必要になったときに読み直される。会話の中だけで伝えた指示と、まだ読み直されていない上記のファイルの指示は、圧縮の後に消えていることがある［A-2026-12-22-70］
- サブフォルダの `.claude/rules/` のファイルは、そのサブフォルダの CLAUDE.md と同じく、必要になったときに読まれる［A-2026-12-22-70］
- `--add-dir` で足したフォルダの CLAUDE.md は、既定では読まれない（`CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` で読む）［D-claude-code-memory］
- `AGENTS.md` は、作業フォルダとその上位に CLAUDE.md・`.claude/CLAUDE.md`・CLAUDE.local.md が1つもないときだけ読まれる〔v2.1.277以降〕［D-claude-code-memory］
- 指示ファイルの古い内容・矛盾の点検は `/doctor prompt-audit`〔v2.1.283以降〕［D-claude-code-memory］
- 読み込まれたかどうかは、Remote Control をオフにした新しいセッションで `/context all` を実行し、「Memory files」に `CLAUDE.md` があるかで確かめる［A-2026-12-21-12］
- 型チェックなどのコマンドを CLAUDE.md に書くのは、Claude が自分で確かめるため。Claude Code に実行させ、失敗したら Claude を作業に戻すには `Stop` フックを使う［A-2026-12-21-12］
- プロジェクトの指示ファイルでの、作業フォルダの外に解決される取り込み（ホームの `~/…` など）は外部の取り込み。そのプロジェクトで対話の端末セッションを始めたとき最初に、ファイルを並べた承認ダイアログが出る。断ると取り込みは無効のままで、ダイアログは二度と出ない［A-2026-12-12-21］

### スキル

- 置き場所：`~/.claude/skills/<名前>/SKILL.md`（個人）、`.claude/skills/<名前>/SKILL.md`（プロジェクト）。下位フォルダの `.claude/skills/` は、そのフォルダのファイルを読み書きしたときに読まれる［D-claude-code-skills］
- 通常のセッションでは、説明（`description`）だけが文脈に入り、本文は呼び出されたときに読まれる［D-claude-code-skills］
- frontmatter のフィールドはすべて任意で、`description` が推奨。`name` を省くとフォルダ名がコマンド名になる［D-claude-code-skills］
- `description` と `when_to_use` は、一覧では合わせて1,536字で切られる。主な用途を先頭に書く［D-claude-code-skills］
- frontmatter は、ファイルの1行目が `---` のときだけ読まれる。YAMLが壊れていると、本文だけが読まれ、説明での自動起動が効かない［D-claude-code-skills］
- フィールド名は表のとおりに書く（ハイフン区切り、`when_to_use` だけ下線）。未知のフィールドはエラーなしで無視される［D-claude-code-skills］
- 起動の制御：`disable-model-invocation: true` は人が `/名前` で呼ぶ専用、`user-invocable: false` は Claude だけが呼ぶ［D-claude-code-skills］
- `allowed-tools` に書いたツールは、スキルを呼び出すと一時的に承認なしで使える。主会話では、呼び出したターンが終わった後にメッセージを送ると許可が消える。セッション全体で許可するときは権限設定の allow ルールに足す［A-2026-12-06-4］
- auto モードでは、`allowed-tools` に書いた Bash・PowerShell のコマンドも分類器が止めることがある［D-claude-code-skills］
- 同梱スクリプトを承認なしで動かすときは、`allowed-tools` の Bash ルールと本文のコマンドを一致させる。公式の例は両方でパスを引用符で囲む（`Bash("${CLAUDE_SKILL_DIR}/scripts/render.sh" *)` と `"${CLAUDE_SKILL_DIR}/scripts/render.sh" <csv-file>`）［A-2026-12-01-9］
- `context: fork` を付けると、スキルを別のサブエージェントの文脈で実行する［D-claude-code-skills］
- フォークしたスキルは、`background: false` を付けなくても、VS Code 拡張のチャットパネル・`-p`・Agent SDK では結果を待つ。ほかに、`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` のとき、同じスキルの前の呼び出しが実行中のとき、セッション内の定期タスクがそのスキルを起動したときも待つ［A-2026-12-08-2］
- 呼び出された本文は会話に残り続け、後のターンで読み直されない。作業全体に効かせたい指示は「編集のたびに〜する」のように書く［D-claude-code-skills］
- `paths` は、スキルを自動で起動させるファイルのglob（カンマ区切りかYAMLの配列）。基準は作業ディレクトリで、その外のファイルには当たらない。主会話では、同じGit worktree内のサブディレクトリへ `cd` しても、主たる作業ディレクトリが基準のまま［A-2026-11-20-13］
- 新しいスキルが一覧に出ないときは `/reload-skills` を実行する［A-2026-11-20-13］
- `claude -p` とパイプ実行では、パイプで渡した引数（単純な1語を超えるもの）を使うスキル・コマンドの `!` 行の実行は Claude に任される。信頼できる引数は指示文で渡す〔v2.1.348以降〕［A-2026-12-15-11］
- 圧縮の後は、各スキルの先頭5,000トークンだけが残る（合計25,000トークンまで）。大事な指示を SKILL.md の上のほうに置く［D-claude-code-skills］
- 本文は短くする。長い資料は同じフォルダの別ファイルに置き、SKILL.md から参照する［D-claude-code-skills］
- スキルが多いと、一覧の説明が削られる（一覧の予算は文脈の1%）。起動しないときは、説明に利用者が言いそうな語が入っているかを確かめる［D-claude-code-skills］
- frontmatter が読めないファイルは `claude plugin validate .claude/skills` で探せる〔v2.1.233以降〕［D-claude-code-skills］
- サンドボックスが有効な間（無効にした後も再起動まで）は、下位フォルダのスキルは、そのフォルダのファイルを扱っても読み込まれない。そのフォルダで起動するか、`/cd` でパスを指定して移る［A-2026-12-04-12］
- frontmatter の `shell` の既定は `bash`（Git Bash のない Windows では `powershell`）。Git Bash のない Windows で `shell: bash` を指定したスキルは、コマンドを実行する前に失敗する［A-2026-12-04-12］
- 古いモデル向けに書かれたエージェントのコード（ループの上限、サブエージェント、文脈管理など）は、`/claude-api harness-audit` で洗い出して修正案を差分で受け取れる〔v2.1.335以降〕［A-2026-12-02-35、A-2026-12-04-12］
- MCPサーバーが出すスキルは v2.1.331 以降で使える（claude.ai のコネクタのスキルは v2.1.347 以降）。サーバー側の内容なので、frontmatter の `allowed-tools`・`disallowed-tools`・`hooks`・`model`・`effort`・`context`・`agent`・`background`・`shell`・`paths`・`metadata` は無視され、`!` コマンドは動かず、`@` 参照のファイルは添付されず、`${CLAUDE_PROJECT_DIR}`・`${CLAUDE_SESSION_ID}` は置き換えられない。補助ファイルはMCPリソースとして読まれる［A-2026-11-25-6、A-2026-12-19-14］
- MCPサーバーのスキルは v2.1.353 で一般提供になった。`/` メニューでは `サーバー名:スキル名` と表示され、ほかのスキルは名前のまま［A-2026-11-24-52、A-2026-12-18-40］
- Bedrock・Vertex・Foundry などのクラウドでも、管理者が管理設定の `disableDirectMcpSkills` を `false` にすると、MCPサーバーのスキルを使える。`claude -p` では使えない〔v2.1.347以降〕［A-2026-12-14-2、A-2026-12-18-40］
- frontmatter の `model` は、人が `/名前` でスキルを実行したターンにだけ効く。Claude が呼び出したときは、セッションのモデルのまま［A-2026-11-26-20］
- plan モード、auto モード、モデルの制限の下でも、セッションのモデルのままになることがある。`context: fork` では、値はフォークしたサブエージェントの呼び出しごとのモデルになる［A-2026-11-30-2］
- プロジェクト・プラグインのスキル・コマンド・エージェントは、ファイル先頭の frontmatter が64KBを超えると読み込まれない。該当のファイルは `/status` に出る〔v2.1.340以降〕［A-2026-12-08-11］
- フォルダ名 `synced` と `anthropic-skills` は予約されていて、その名前のスキルは読み込まれない［D-claude-code-skills］
- 端末で claude.ai のアカウントのスキルを取り込むとき、短い非対話実行はダウンロード前に終わることがある。取り込んで一覧を待ってから指示に答えさせるには `CLAUDE_CODE_SYNC_SKILLS=1` を設定する［A-2026-11-29-4］
- `CLAUDE_CODE_SYNC_SKILLS` なしの取り込みには、機能フラグの取得と claude.ai の `/login` が要る。機能フラグの取得を止める `DISABLE_TELEMETRY`・`DO_NOT_TRACK` だけを設定した場合は、v2.1.341 以降なら取り込める（`ANTHROPIC_BASE_URL` を Anthropic 以外のホストに向けていると取り込めない）。ログインより優先されるプロファイル・フェデレーションの資格情報があるときや、`ANTHROPIC_AUTH_TOKEN`・`CLAUDE_CODE_OAUTH_TOKEN`・`apiKeyHelper` を設定したときは、自動では取り込まない［A-2026-11-29-4、A-2026-12-11-11］
- 変数の有無にかかわらず取り込まない端末のセッションの例：`CLAUDE_CODE_OAUTH_TOKEN` だけで `~/.claude.json` にアカウントがない、claude.ai の資格情報がない（APIキーだけなど）、Claude apps gateway、サードパーティのプロバイダー、`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` を設定［A-2026-11-29-4］
- `--bare`・`--safe-mode`、管理設定でスキルをプラグイン由来に限定したセッション、`user` を含まない `--setting-sources` でも取り込まない［A-2026-11-29-4］
- 端末・VS Code・クラウドのセッションでは、claude.ai から取り込んだスキルの `!` コマンドが、通常の権限確認のもとで実行されうる。端末と VS Code で止めるときは設定 `disableSkillShellExecution` をオンにする（自分のスキルとプラグインの `!` コマンドも止まる）［A-2026-12-03-8、A-2026-12-04-12］
- 名前が `ship`・`ship-local`・`steward` のスキル・コマンドは、`/ship` が使える環境では読み込まれず、組み込みの `/ship`・`/steward` が使われる。組み込みスキルと同名のスキルは、Claude Code が予約している名前でない限り、組み込みのコマンドを置き換えうるが別名は置き換えない（例：プロジェクトの `doctor` スキルは `/doctor` を置き換え、別名 `/checkup` は組み込みのスキルを動かす）。自分のスキルが読み込まれたかは、端末のセッションの `/skills`（組み込みのスキルは出ない）で確かめる［A-2026-11-24-43、A-2026-11-24-16、A-2026-12-02-28、A-2026-12-17-69］
- claude.ai から同期したスキルが組み込みやローカルのコマンドと同名のとき、同期したほうは `/anthropic-skills:pdf` のような完全な名前で呼ぶ。`/名前` はもう一方を動かすことがある［A-2026-12-17-69］
- `permissions.additionalDirectories` のフォルダのスキル・コマンド・サブエージェントを読ませるには、プロジェクトの `.claude/settings.local.json` にそのフォルダを書き、そのフォルダとプロジェクトを信頼する〔v2.1.349以降〕。Git リポジトリでないか、このファイルを Git が追跡したことがあるときは `--add-dir` で渡す［A-2026-12-17-66］
- `context: fork` のスキルが、`-p` や SDK で最後の本文でなく `Skill execution completed` などを返すときは、v2.1.349 以降へ更新する［A-2026-12-16-44］

### サブエージェント

- 置き場所と優先順：`--agents` で渡すJSON（そのセッションだけ）、`.claude/agents/`（プロジェクト）、`~/.claude/agents/`（個人）の順。同名は優先度の高いものが使われる［D-claude-code-sub-agents］
- 定義ファイルは、YAML の frontmatter と、システムプロンプトになる本文（Markdown）でできている［D-claude-code-sub-agents］
- 必須は `name` と `description`。`name` がない、`description` がない、1行目が `---` でない、YAMLが壊れている、のどれかがあると、読み飛ばされる［A-2026-11-20-5］
- 複数語のフィールド名は camelCase（`maxTurns`・`disallowedTools`・`permissionMode`）。未知のフィールドはエラーなしで無視される［D-claude-code-sub-agents］
- 読み込まれたサブエージェントのトップレベルの綴り違いのフィールドは、`claude --debug` を実行して、デバッグログ `~/.claude/debug/<session-id>.txt` の `does not recognize or apply` で探す〔v2.1.296以降〕［A-2026-12-10-103］
- 主なフィールド：`tools`（省くと全ツールを継承）、`disallowedTools`、`model`、`permissionMode`、`maxTurns`、`skills`（本文ごと先に読ませる）、`effort`、`isolation: worktree`［D-claude-code-sub-agents］
- `model` には `sonnet`・`opus`・`haiku`・`fable`、モデルID、`inherit` が書ける。省くと、呼び出した会話と同じモデルで動く［D-claude-code-sub-agents］
- `autoCompactWindow` は `200000` のように100000以上の整数で書く〔v2.1.296以降〕。値が無視されたかは、`claude --debug` を実行してデバッグログの `invalid autoCompactWindow` を探して確かめる［A-2026-12-08-3］
- `CLAUDE_CODE_AUTO_COMPACT_WINDOW` も設定したときは、`autoCompactWindow`・モデルの文脈窓・その変数の窓のうち最小のものが使われる〔v2.1.312以降〕［A-2026-11-19-13］
- 組み込みの Explore と Plan は、Bash と MCP のツールを使える（Edit・Write・NotebookEdit は除く）。読み取り専用とは扱わない［A-2026-12-03-9］
- `tools` に Bash を入れたサブエージェントは、Edit・Write がなくても Bash でファイルを変えられる［A-2026-12-03-9］
- 定義の `mcpServers` は、継承するMCPサーバーに足す指定で、絞る指定ではない。プラグインのサブエージェントでは無視される［A-2026-12-03-9］
- `claude --agent <名前>` は、セッション全体をそのサブエージェントのツール制限とモデルで動かす。`Explore` などの組み込みサブエージェントも渡せる［A-2026-11-29-5］
- サブエージェントは、新しい独立した文脈で始まる。会話履歴・呼び出し済みのスキル・読み込み済みのファイルは見えない［D-claude-code-sub-agents］
- サブエージェントのシステムプロンプトは、定義の本文と環境情報だけで、Claude Code 本体のシステムプロンプトは入らない［D-claude-code-sub-agents］
- CLAUDE.md の階層は、サブエージェントにも読み込まれる（組み込みの Explore と Plan は読まない。`omitClaudeMd: true` で外せる〔v2.1.271以降〕）［D-claude-code-sub-agents］
- 非対話実行では、`--append-subagent-system-prompt` ですべてのサブエージェントのシステムプロンプトに文を足せる〔v2.1.205以降〕［D-claude-code-sub-agents、D-claude-code-cli-reference］
- 1セッションで同時に動くサブエージェントの既定の上限は64（メモリ4GB以下では32）。`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` で変える〔v2.1.349以降〕［A-2026-12-16-44］
- `claude -p` とSDKでは、サブエージェントが起こしたサブエージェントのうち、待つのは前景のものだけ。背景のものは、起こした側より長引けば主会話へ報告する［A-2026-11-20-5］
- 同じ作業をサブエージェントに渡しても、答えは良くならない。使いどころは、並列の作業、出力の多い作業の切り離し、経緯を見ていない目でのレビュー［D-claude-code-best-practices］

### 設定ファイル

- 設定ファイルは `~/.claude/settings.json`（個人）、`.claude/settings.json`（プロジェクト共有）、`.claude/settings.local.json`（個人・そのプロジェクトだけ）と、組織の管理設定［D-claude-code-settings］
- 優先順は高い順に、管理設定、コマンドライン（`--settings`）、`.claude/settings.local.json`、`.claude/settings.json`、`~/.claude/settings.json`［D-claude-code-settings］
- `permissions.allow` のようなリストは、上書きではなく各ファイルの分が合わさる［D-claude-code-settings］
- 1回の実行だけ設定を変えるときは `--settings <ファイルかJSON>`。渡したキーだけが上書きされる。`Managed`・`Global config` のキーと、`prependPlugins` など一部のユーザー設定のキーは `--settings` では設定できない［A-2026-11-23-2、D-claude-code-cli-reference］
- 読み込む設定の範囲は `--setting-sources user,project,local` で絞れる［D-claude-code-cli-reference］
- 環境変数は、この優先順の段には入らない。設定キーとどちらが勝つかは、組み合わせごとに決まっている［D-claude-code-settings］
- `-p` は、壊れた個人・プロジェクト・ローカルの設定ファイルや値を、ダイアログなしで読み飛ばして続ける（管理設定が解析できないときを除く）。読み込まれなかったファイルの中身は、フック・権限ルール・サンドボックス設定を含めて効かない［A-2026-11-25-5］
- 既定の `text` 形式の `-p` では、読み込まれなかったものと読み飛ばした項目が標準エラーに出る。設定が効かないときは、端末で `claude doctor` を実行して落とされたものを確かめる［A-2026-11-25-5］

## 操作別の注意

### セッションの再開

- `--continue`（`-c`）は直近の会話を続ける。`claude -p --continue` は、`-p` やSDKで作ったセッションも対象にする［D-claude-code-headless、D-claude-code-cli-reference］
- `--resume` には、セッションID・セッション名・セッションの `.jsonl` ファイルの絶対パスを渡せる。IDなら別のフォルダからでも再開できる［D-claude-code-headless、D-claude-code-cli-reference］
- セッションIDは `claude -p "..." --output-format json` の `session_id` から取る［D-claude-code-headless］
- 再開時に新しいIDで枝分かれさせるときは `--fork-session`。IDを自分で決めるときは `--session-id <UUID>`［D-claude-code-cli-reference］
- システムプロンプトは、会話の最初のリクエストで記録され、`--resume`・`--continue` の後もそれが使われる。再開のたびに作り直すときは `--system-prompt-snapshot off`〔v2.1.257以降〕［D-claude-code-cli-reference］
- `--bare` では、この記録は既定でオフ（`--system-prompt-snapshot on` でオン）［D-claude-code-cli-reference］
- `-p`・SDK・クラウドのセッションを再開したとき、空のメッセージやバックグラウンド作業の報告の後だと、それ以前の会話が失われる不具合は v2.1.352 で直った［A-2026-12-17-75］
- 再開した実行の `total_cost_usd` は、それまでの実行分を含む合計になる［D-claude-code-headless］

### 権限モードと承認

- `--permission-mode` の値は `default`（表示名は Manual。`manual` も可）・`acceptEdits`・`plan`・`auto`・`dontAsk`・`bypassPermissions`［D-claude-code-cli-reference、D-claude-code-permission-modes］
- 承認なしで動く範囲：`default` は作業フォルダ内のファイル読み取りとサブエージェントの起動など承認の要らない操作だけ（編集・シェルコマンド・ネットワーク要求の多くは承認を求める）、`acceptEdits` は読み取り・ファイル編集・`mkdir` などのファイル操作、`auto` は分類器の確認つきで全部、`dontAsk` は読み取りと、許可ルールかフックが承認したほとんどの呼び出しだけ、`bypassPermissions` は一部の例外を除いて全部［A-2026-11-20-10、A-2026-11-20-11、A-2026-11-23-1、A-2026-12-11-9］
- `plan` モードを読み取り専用として当てにしない。ファイルツールの編集は承認まで通常止まるが、計画中に動くシェルコマンドはファイルを変えうる［A-2026-12-11-9、A-2026-12-11-10］
- 2027年2月16日から、v2.1.348 以降では、クラウドプロバイダー（Amazon Bedrock など）か Claude apps gateway のセッション、機能フラグの取得をリポジトリの設定ファイルの外の環境変数で止めたセッション、VS Code のテレメトリ設定がオフの拡張機能のセッションで、plan モード中のシェルコマンドが分類器の審査の代わりに承認の確認になりうる。組み込みの読み取り専用コマンドと allow ルールが承認するコマンドは確認なしで動く。`dontAsk` から plan モードに入ると、承認が要るコマンドは拒否される［A-2026-12-20-10］
- 上の範囲は手元のPCでの動き。クラウドセッションの Accept edits では、ほとんどのクラウドセッションで、多くのシェルコマンドとファイル編集が確認なしで実行される［A-2026-12-04-8］
- `acceptEdits` は `mv` のたびに確認する。非対話・バックグラウンド・定期実行では `Bash(mv *)` のような allow ルールが要る〔v2.1.340以降〕［A-2026-12-08-11］
- auto モードは、安全確認が危ないと判断した MCP サーバーのブラウザ・シミュレーター操作を、許可ルールがあっても止める〔v2.1.340以降〕［A-2026-12-08-11］
- 管理設定・ユーザー設定のトップレベルに `"defaultMode": "default"` を書いたセッションは、auto ではなく Manual モードで始まる〔v2.1.341以降〕［A-2026-12-09-23］
- サンドボックスのコマンドは、保存済みのSSH・クラウドなどのログイン情報を既定では読まない。許すのは `sandbox.filesystem.allowRead`（個別）か、`sandbox.credentials.preset` を `"none"` にして一覧ごと外す（まとめて）〔v2.1.341以降〕［A-2026-12-09-23、A-2026-12-12-2］
- サンドボックスが有効な `claude -p` では、`aws` や SSH 署名の `git commit` などが失敗しうる。サンドボックス外での再試行に承認が要り、承認する人がいなければ拒否される。資格情報が要るコマンドは、スクリプトを動かすPCで、公式の「A command says you aren't logged in」の手順に従う（下の「Bash サンドボックス」）［A-2026-12-12-16、A-2026-12-12-4］
- auto モードは、v2.1.336 以降、Bash・PowerShell コマンドのより多くを分類器の審査にかける［A-2026-12-03-14］
- auto モードの分類器のモデル：`ANTHROPIC_DEFAULT_SONNET_MODEL` を設定していれば、そのモデル。ただしそれが Sonnet 5.5 以降か Opus 5.5 以降なら、分類器は Sonnet 5 になる。`CLAUDE_CODE_AUTO_MODE_MODEL` に Opus 5 以降か Sonnet 5.5 以降を指定しても受け付けられず、既定の分類器になる［A-2026-12-22-68］
- `CLAUDE_CODE_AUTO_MODE_MODEL` のモデルが使われないときの確かめ順：`/status` の `Auto mode server` が `Enabled`（サーバー側の審査で、異常ではない）、デバッグログの Anthropic 設定の分類器モデル、モデルポリシーによる除外、受け付けられないモデルの指定［A-2026-12-22-68］
- 作業フォルダ外の最初の読み取りで出る確認は、`-p`・Agent SDK・バックグラウンドセッション・VS Code のチャットパネル・デスクトップアプリでは出ず、読み取りはそのまま実行される［A-2026-11-20-2］
- `--allow-dangerously-skip-permissions` は `bypassPermissions` を `Shift+Tab` の切り替えに足すだけで、そのモードでは始めない。対話端末のセッションで切り替えに入っている間は、plan モードでも、計画を承認する前にほとんどの編集とコマンドが承認なしで動くことがある［A-2026-11-25-2、A-2026-11-25-3］
- 開始時のモードは、`--permission-mode`（または `--dangerously-skip-permissions`）、設定ファイルの `permissions.defaultMode`、組み込みの既定の順で決まる［D-claude-code-permission-modes］
- `claude -p` とSDKの組み込みの既定は `default`（Manual）〔v2.1.302以降〕。承認が要る呼び出しは、許可ルール・フック・`--permission-prompt-tool` が承認しない限り拒否される［D-claude-code-permission-modes、D-claude-code-headless］
- 対話の端末と VS Code のセッションの組み込みの開始モードは、全プラン・全プロバイダーで auto〔v2.1.283以降〕［A-2026-12-02-24］
- 端末のセッションで、auto モードの分類器が3回続けて止めると、「Claude Code will automatically block this request」と出て2分間待つ。上下の矢印キーで待たせ続けられる。時間が切れると操作は止められ、Claude は作業を続ける。再試行を許すには、`/permissions` の「Recently blocked」で承認する［A-2026-12-02-24］
- プロジェクトの `.claude/settings.json` と `.claude/settings.local.json` に書いた `defaultMode` の `auto` と `bypassPermissions` は効かない［D-claude-code-permission-modes］
- `--allowedTools` に入れたツールは承認なしで動く。入れていないツールも、承認の要らない呼び出しは動く［D-claude-code-headless］
- auto モードで始めた実行では、中身のない `Bash` の許可は外され、コマンドごとに分類器が判断する［D-claude-code-headless］
- `-p` の auto モードでは、分類器が止めた操作だけが拒否され、実行は続く［D-claude-code-best-practices］
- auto モードが操作を確認できなかったとき、`claude -p` とSDKの実行は `is_error: true`・終了コード1で終わる。`CLAUDE_CODE_DISABLE_UNCHECKED_ACTIONS_ERROR=1` でこの扱いを外せる〔v2.1.337以降〕［A-2026-12-04-21］
- auto モードの審査をサーバーが返さない（応答が審査結果の前に終わる、結果が読めない形で届く、直接接続でサーバーの確認が時間切れなどで失敗する）と、Claude Code は審査なしで実行せず、その操作を拒否する。LLMゲートウェイやプロキシが応答を途中で切る・結果を読めなくすることでも起きる［A-2026-12-09-1］
- ゲートウェイが審査を止めていて auto モードが操作を拒否するときは、運用者に審査の要求と結果を通すよう頼む。直るまでは Manual モードに切り替え、`-p` のように確認を出せない実行では、Claude にさせたい操作の allow ルールも足す［A-2026-12-09-1］
- `CLAUDE_CODE_AUTO_MODE_SERVER=0` で、サーバーに尋ねず Claude Code 自身の分類器の要求だけを使う。直接接続で `1` にすると、審査がまだないセッションで審査をオンにする（`CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` があれば効かない）。この変数は直接接続では v2.1.281 以降［A-2026-12-09-1］
- auto モードは、安全確認を実行できないとき、拒否せず確認を出す場合が増えた。作業フォルダ外の最初の読み取りの1回きりの確認は廃止され、外の読み取りは `permissions.blockReadsOutsideWorkingDirectories` で止められる〔v2.1.339以降〕。このキーは、MCPサーバーが自分で開くファイルは制限しない［A-2026-12-07-3、A-2026-12-27-1］
- `dontAsk` は、確認が要る呼び出しをすべて拒否する。明示の ask ルールに当たるものと `AskUserQuestion` は、許可ルールがあっても拒否される［D-claude-code-permission-modes、D-claude-code-headless］
- `--permission-prompts none` は、承認できる人がいない実行で使う〔v2.1.259以降〕。確認が要る要求は拒否され、Claude には再試行しないよう伝わり、`AskUserQuestion` のような人の回答が要るツールは外される［D-claude-code-headless］
- `--permission-prompts none` は1回の実行だけに効く。以後の実行でも効かせるときは、設定の `permissions.denyInsteadOfPrompting` を `true` にする［D-claude-code-headless］
- 拒否された呼び出しは、`stream-json` では `permission_denied` のメッセージと、最後の結果の `permission_denials` に出る［D-claude-code-headless］
- 承認を外部のツールに任せるときは `--permission-prompt-tool mcp__<サーバー>__<ツール>`［D-claude-code-cli-reference］
- `bypassPermissions`（`--dangerously-skip-permissions`）は、隔離したコンテナ・VMの中だけで使う。Linux と macOS では、root や `sudo` でこのモードを始めることも、切り替えに許可することも拒否されるので、root でないユーザーで起動し直す［A-2026-12-16-33］
- `bypassPermissions` でも deny ルールは効く。allow ルールは効果がない［D-claude-code-permission-modes］
- `--restricted` を付けた起動では `bypassPermissions` が拒否され、`Error: bypassPermissions not supported in restricted mode` になる。`--dangerously-skip-permissions` など有効にしている指定を外すか、`--restricted` なしで起動する〔v2.1.248以降〕［A-2026-11-19-10］
- auto モードでは、サーバー側の分類器の審査のもとで、作業ツリーがきれいな状態の `git reset --hard` が止められることがある。止められた後は分類器がきれいな状態を見て、Claude の再試行を許可できる［A-2026-11-19-10］
- auto モードの分類器は、Agent ツールで起こしたサブエージェントの作業を3か所で確認する。エージェントチームのチームメイト以外のサブエージェントが終わると、親が読む前にその作業と最終報告を審査する。指摘や審査の拒否があっても報告は警告つきで届き、分類器が使えないときは確認を促す注記つきで届く［A-2026-11-22-1］
- `web-fetch` サブエージェントは、`WebFetch(domain:...)` の許可ルールか事前承認ドメインがタスク内の全URLを覆うとき、最初の2つの確認を省けることがある。その場合は `dontAsk` モードで始まり、承認が要る別の取得は拒否される。3つ目の確認は残る［A-2026-11-22-1］
- どのモードでも自動承認されないもの：明示の ask ルールに当たるツール、`AskUserQuestion`、重要なパスへの `rm`・`rmdir` と `Dangerous rm operation not ruled out` と判定された Bash コマンド（この2つは、auto モードの分類器が判断するものを除く）、MCP イベント（ベータ）の購読。重要なパスの削除は、allow ルールや `PreToolUse` フックの `"allow"` では承認できない。サンドボックスの auto-allow は、インラインスクリプト内の一部の削除を承認しうる［A-2026-12-11-9、A-2026-12-16-33、A-2026-12-17-65］
- 重要なパスの削除の確認は、auto・`bypassPermissions` では端末で承認を求め、2分のカウントダウンが出ることがある。auto モードは、確認を出せない場所（端末の外、in-process のチームメイト、バックグラウンドで起こしたサブエージェント）では拒否する。`bypassPermissions` では、チームメイトとバックグラウンドのサブエージェントの確認にカウントダウンはない［A-2026-12-18-33］
- シェルの解析が追えないコマンド（`cd` を2回以上するもの、サブシェルを使うものなど）は、作業フォルダ内のパスだけを指していても確認が出る。サンドボックスが実行を縛っているときは出ない［A-2026-12-18-33］
- `X=1; ls` のように変数を設定する Bash コマンドが、セッションの序盤に確認を出す（`-p` では拒否される）不具合は v2.1.352 で直った（v2.1.333 から出ていた）。ホームフォルダが Git リポジトリのとき、その下で git コマンドが毎回確認を出す不具合（v2.1.349 から）も直った。確認には、そのリポジトリを信頼して質問を終えるコマンドが表示される［A-2026-12-17-75］
- MCP ツールの1つの引数に対する deny・ask ルールを、設定ファイルに書ける〔v2.1.352以降〕。形は `mcp__<サーバー>__<ツール>(param:value)`［A-2026-12-17-75、A-2026-12-24-7］
- auto モードでは、コネクタのツールを、承認を求める設定（Needs approval）にしていても、確認なしで使うことがある。自分が始めたクラウドセッションで先に確認させるには、コネクタの設定でそのツールを Always ask にする（選べる場合）［A-2026-12-23-40］
- auto モードの分類器は、`rm -rf "$DIR"/*` のように対象を事前に確かめられない重要なパスへの `rm` を、既定では次のセッションでだけ承認・拒否の判断をする：クラウドセッション／macOS・Linux・WSL で v2.1.340 以降かつ機能フラグの取得がオン／ネイティブ Windows の Git Bash で `rm` を実行するセッション（v2.1.358 以降かつ機能フラグの取得がオン。`cd out && rm -rf` のように対象が直接書かれていない場合も、確認や拒否の代わりに検査する）／Claude Desktop on 3P のローカルセッション（macOS・Linux は Claude Code v2.1.347 以降、Windows は v2.1.358 以降）［A-2026-12-28-1、A-2026-12-24-12］
- MCP イベントの購読は、`dontAsk` では allow ルールや `PreToolUse` フックでも承認できない［A-2026-12-16-33］
- Google Drive・Gmail・Microsoft 365 以外のコネクタへ、手元のPCからファイルを送る最初の1回は、`bypassPermissions` を含むどのモードでも自動承認されない。`dontAsk` では allow ルールや `PreToolUse` フックでも承認できず、auto モードでは分類器が許可しても、許可ルールが当たっていても、確認が出る［A-2026-12-07-1］
- 権限ルールは Claude Code が強制する。指示文や CLAUDE.md に書いても、許可・禁止は変わらない［D-claude-code-permissions］
- 組み込みの読み取り専用 Bash コマンド（`ls`・`cat`・`grep`・`find`・`git` の読み取り形など）は、作業フォルダ内のパスでは確認なしで動く。作業フォルダの外のパスでは多くが確認を求める。確認を出させるには ask ルールを足す［A-2026-12-12-19］
- 別のリポジトリへ `cd` した後の `git status` などは確認が出ることがある〔v2.1.325以降〕。`permissions.additionalDirectories` に足しても止まらない［A-2026-12-12-19］
- `--allowedTools` に書かなくても、読み取り専用コマンド（`git diff --staged` など）は動く。コミットの例では `git commit` の規則だけを書いている［A-2026-12-12-16、A-2026-12-12-19］
- リポジトリの中のフォルダだけを信頼している場合、auto モード以外では `git status`・`diff`・`log` が確認を求める。リポジトリの最上位フォルダを信頼する（ホームがリポジトリのときは `--add-dir ~`）〔v2.1.349以降〕［A-2026-12-16-44］
- PowerShell のルールも Bash のルールと同じく、セキュリティの境界ではない［A-2026-12-12-19］
- macOS・Linux・WSL では、ホームフォルダ・ディスク全体・最上位のシステムフォルダの `rm` を、スクリプトの中でも拒否する確認が入った。セルフホストランナーと、一時的な設定フォルダを使う実行には効かない〔v2.1.347以降〕［A-2026-12-14-2］
- Claude が auto モードに止められた操作で作業を終えたとき、その操作を許可する確認が出る。端末のコマンドは `ctrl+x y` で常に許可、`ctrl+x o` で1回だけ許可する〔v2.1.347以降〕［A-2026-12-14-2］
- Windows では、Git Bash のコマンドに直接書いたホームフォルダの `rm` は拒否される。スクリプト内・`bash -c`・PowerShell は対象外〔v2.1.348以降〕［A-2026-12-15-11］
- `permissions.blockReadsOutsideWorkingDirectories`（v2.1.257以降）がオンのとき、`cat` などの認識済みの読み取りコマンドは `bypassPermissions` でも確認が出る。サンドボックス外の再試行も確認が出ることがある［A-2026-12-17-65］
- 上の確認は、auto モードで Anthropic API に直接つなぎサーバー側の審査があるときは、分類器が審査する（サンドボックス外の再試行を除く）［A-2026-12-17-65］
- クラウド・ゲートウェイやプロキシ・審査なしの auto モードでは、ほかのモードと同じく確認が出る。ユーザー設定・管理設定・`--settings` で `sandbox.autoAllowBashIfSandboxed` をオンにしていると、読み取り禁止を強制するサンドボックスで動く認識済みの読み取りコマンドは分類器が審査する（作業フォルダの外へ出るシンボリックリンクを指すコマンドは確認が出る）［A-2026-12-17-65］
- 上の設定がオンでも、auto モードと plan モードは通常のシェルコマンドでは確認を出さず、auto モードでは分類器が判断する。`Read` は作業フォルダ外を拒否する〔v2.1.349以降〕［A-2026-12-16-44］

### Bash サンドボックス

- 対象は macOS・Linux・WSL2。Linux・WSL2 は `bubblewrap` と `socat` が要る。ネイティブ Windows では使えない［A-2026-12-12-3］
- サンドボックスのモードは2つ。通常の権限（既定）と auto-allow（`sandbox.enabled` と `sandbox.autoAllowBashIfSandboxed` を `true`）。auto-allow は、auto モードのコマンドを承認しない（分類器が審査する）〔v2.1.345以降〕［A-2026-12-12-3］
- auto-allow でも確認が出るもの：deny・ask ルールに当たるコマンド、`FOO=bar npm test` のように変数を先に置くコマンド、PowerShell、plan・auto モード、重要なパスへの `rm`・`rmdir`（plan モードの外では、インラインスクリプト内の一部の削除は確認なしで承認されうる。auto モードは v2.1.345 以降は対象外）［A-2026-12-12-2、A-2026-12-17-65］
- サンドボックスで動く Monitor は Bash の権限ルールに従う（一部の場合は確認が出る）〔v2.1.349以降〕［A-2026-12-16-44］
- macOS・Linux のサンドボックスは、シェルの起動ファイルを空のフォルダで実行する。プロジェクト内だけのエイリアスや関数は読み込まれない。Claude Desktop の変数も読み込まれないので、設定の `env` に書く〔v2.1.349以降〕［A-2026-12-16-44］
- シェルが `.zshenv` のような起動ファイルを毎回読む場合、変数を設定する Bash コマンドをサンドボックス外で動かす前に確認が出て、`claude -p` では拒否される〔v2.1.349以降〕［A-2026-12-16-44］
- サンドボックスが起動できないと、既定ではコマンドがサンドボックスなしで動く。起動を拒否させるには `sandbox.failIfUnavailable` を `true` にする［A-2026-12-12-3］
- サンドボックス外での再試行を止めるには `sandbox.allowUnsandboxedCommands` を `false`（`/sandbox` の Strict sandbox mode）にする［A-2026-12-12-3］
- 許可していないホストは、権限モードが決める。`dontAsk` はブロック、`bypassPermissions` は確認なしで接続する。確認なしで拒否するには `sandbox.network.strictAllowlist` を `true` にする。許可するホストは `sandbox.network.allowedDomains` に書く［A-2026-12-12-2、A-2026-12-12-3］
- 既定で隠れる場所：`~/.ssh`（`known_hosts`・`allowed_signers`・`*.pub` 100個まで以外）、`~/.aws`、`~/.config/gcloud`、`~/.azure`、`~/.okta`、`~/.vault-token`、Terraform の資格情報、`~/.gnupg`、Claude Code のサインインのトークン〔v2.1.341以降〕。隠れるのはサンドボックス内のコマンドだけで、Read ツールとサンドボックス外の再試行は読める（止めるのは `Read(~/.aws/**)` の deny ルール）［A-2026-12-12-2］
- `aws`・`vault` が資格情報なしと言うときは、その場所を `sandbox.filesystem.allowRead` に足す。`gcloud`・`az` は、必要なコマンドを `sandbox.excludedCommands` に足す（`~/.config/gcloud`・`~/.azure` への書き込みは許さない）［A-2026-12-12-4］
- AWS のロール・SSO のプロファイルは、`~/.aws/cli/cache`（SSO は `~/.aws/sso/cache` も）を作って `sandbox.filesystem.allowWrite` に足す。SSH 鍵で署名するコミットが `No private key found` で失敗するときは、秘密鍵を `allowRead` に足す。GPG 署名のコミットが `No secret key` で失敗するときは、サンドボックスの外でコミットする［A-2026-12-12-4］
- SSH の Git が失敗するときは、ポートなしのホストを `allowedDomains` に足し（Bitbucket の `ssh.bitbucket.org` は別に足す）、鍵ファイルと `~/.ssh/config` を `allowRead` に足す。SSH エージェントのソケットは既定でブロックされるので、鍵ファイルを使う［A-2026-12-12-4］
- `ssh`・`dig`・多くのデータベースクライアントはサンドボックスのプロキシを使わず、許可したホストにも届かない。`sandbox.excludedCommands` に足す。localhost のサーバーへは、macOS は `sandbox.network.allowLocalBinding`、Linux・WSL2 は `excludedCommands`［A-2026-12-12-4］
- `.claude` の設定ファイル・`.mcp.json`・`.git/hooks`・`.git/config` などへの書き込みは、作業フォルダ内でも失敗しうる（`git config user.name` など）。その編集は Claude Code の外で行う［A-2026-12-12-2、A-2026-12-12-4］

### 権限ルールの書き方

- 形は `Tool` か `Tool(指定)`。例：`Bash(npm run build)`（完全一致）、`Read(./.env)`、`WebFetch(domain:example.com)`［D-claude-code-permissions］
- 評価の順は deny、ask、allow。先に当たったものが結果になる。狭い allow で、広い deny や ask に例外を作ることはできない［D-claude-code-permissions］
- 権限ルールは、既定ではすべての設定の階層とコマンドライン引数の分が合わさる（ワークスペースの信頼を待つ allow ルールを除く）。どれか1つの階層で deny されたツールは、他の階層では許可できない（例：管理設定の deny は `--allowedTools` で上書きできない）［A-2026-11-30-1］
- Bash のルールの `*` は、空白を含む任意の文字列に当たる。`*` はサブコマンドの後に置く（`Bash(git log *)`。`Bash(git *)` は git の全コマンドを許す）［D-claude-code-permissions］
- `Bash(git diff *)` のように `*` の前に空白を入れる。空白がない `Bash(git diff*)` は `git diff-index` にも当たる［D-claude-code-headless］
- deny にツール名だけを書くと、そのツール自体が Claude から見えなくなる。`Bash(rm *)` のように指定を付けると、当たる呼び出しだけが止まる［D-claude-code-permissions］
- Read・Edit の deny ルールは、組み込みのファイルツールと、Claude Code が解析できるBashコマンドのリダイレクト先・`cat`・`head`・`tail`・`sed`・`tee` などに効く。ファイル名を書かずに読むコマンド（フォルダで `grep -r pattern .`）や、スクリプトが自分でファイルを開く場合には効かない。シェルコマンドをOSの水準で縛るにはサンドボックスを有効にし、サンドボックス外での再試行を止める［A-2026-11-20-3］
- Read・Edit のルールは、MCPサーバーが自分で開くファイルには効かない。サーバー経由のファイルアクセスを絞るには次の3つを使う［A-2026-12-27-1］
- MCPのファイルツールは deny ルールで止める。`read_file` というツールなら `mcp__*__read_file` を deny すると、全サーバーで止まる。サーバー名を書くルールは、サーバーの名前を変えると当たらなくなる［A-2026-12-27-1］
- サーバーがファイルをリソースとして出すこともある。MCPリソースの読み取りと MCP スキルの補助ファイルの読み取りに使われる `ReadMcpResourceTool` を deny する［A-2026-12-27-1］
- 呼び出しのパスは `PreToolUse` の command フックで確かめ、deny したいパスに解決される呼び出しを止められる。フックの失敗でも止めるには `"onFailure": "block"` を付ける。フォルダ全体の検索のように、パスを書かずにファイルへ届く呼び出しは止まらない［A-2026-12-27-1］
- `Edit(*)`・`Write(*)`・`NotebookEdit(*)` の allow ルールが事前に承認するのは作業フォルダ内だけ〔v2.1.317以降〕。作業フォルダの外も承認するときは、ツール名だけ（`Edit`・`Read` など）を書く。保護パスへの書き込みとネットワークパスの読み取りは、それでも承認されないことがある［A-2026-11-26-17］
- ファイルツールの `(*)` の allow ルールで作業フォルダに留めようとしない（v2.1.317 より前はツール名だけと同じ扱い。以後も、Anthropic が作業フォルダの制限を切ると同じになりうる）。留めるときは、作業フォルダ外の読み書きを deny ルールで止める［A-2026-11-26-17］
- 起動時の警告が `Read(*)` のルールは `adds nothing to Read's default` と言うときは、そのルールを設定ファイルから消してよい［A-2026-11-26-17］
- `src/**` のように `/**` の前がフォルダ1つの相対パターンは、allow ルールより deny・ask ルールのほうが深い階層まで当たる［A-2026-12-04-9］
- ルールには正式なツール名を使う。画面上の表示名（例：`Stop Task`）では当たらない［D-claude-code-permissions］
- 組み込みツールの入力パラメーターで止める・確認を出すには、deny か ask のルールを `Tool(param:value)` で書く（例：`Agent(isolation:*)`）。対象は値が文字列・数値・真偽値のトップレベルのパラメーターで、入れ子の項目は指定できない。allow ルールにはこの形を使わず、ツールごとの指定を使う。ほとんどのツールで値に `*` が使え、`*` がなければ値の全体が一致する必要がある［A-2026-12-24-7］

### ツールの制限

- `--allowedTools`：承認なしで動かすツール（権限ルールの書き方で書く）［D-claude-code-cli-reference］
- `--tools`：使える組み込みツールそのものを絞る（`""` で全部オフ、`"Bash,Edit,Read"` のように列挙）。MCPツールには効かない［D-claude-code-cli-reference］
- `--disallowedTools`：deny ルール。`"mcp__*"` で全MCPツールを外す［D-claude-code-cli-reference］
- MCPサーバーを渡したものだけにするときは `--strict-mcp-config --mcp-config <ファイル>`。成果物（artifacts）の公開に使う組み込みの `claude-artifacts` サーバーは、成果物をオフにしない限り、このフラグでも読み込まれうる［A-2026-12-24-6］
- `--restricted` は評価ハーネス向けで、WebFetch と、コマンドやコードを実行する組み込みツールを外す（残すツールは `--tools` に個別に書く）。フラグで渡したフック・プラグイン・MCPサーバーは、なおコマンドを実行できる〔v2.1.248以降〕［A-2026-11-29-2］
- `--restricted` では、組み込みのファイルツールは作業フォルダと Claude Code 自身の一部のファイルに限られる。読む設定は管理設定と `--settings` だけで、`bypassPermissions` と新しいクラウドセッションは拒否される［A-2026-11-29-2］
- `-p` に `--mcp-config` を付けると、最初のターンの前にサーバーの接続を待つ（既定で最大30秒）。ツール一覧がキャッシュ済みのリモートサーバーは待たず、`system/init` で `pending` と出る。検証に落ちた項目は飛ばされ、実行は続く。`stream-json` の `system/init` の `mcp_servers` と `mcp_server_errors` で確かめる［A-2026-12-17-63、A-2026-12-17-64］

### 出力形式

- スキーマに合うJSONは、`--output-format json` と `--json-schema '<JSON Schema>'` を併せて指定する。結果は `structured_output` に入る［D-claude-code-headless］
- スキーマが不正だと `Error: --json-schema is not a valid JSON Schema` で終了する。`format` キーワードは検証されない［D-claude-code-headless］
- 拒否などで有効な構造化出力が出なかったときは `structured_output` がない。使う前に有無を確かめる［D-claude-code-headless］
- `stream-json` の最初のイベント `system/init` に、モデル・ツール・MCPサーバー・読み込んだプラグインが出る。プラグインの読み込み失敗は `plugin_errors` に出る［D-claude-code-headless］
- バックグラウンド作業が別のターンを始めたとき、`json` の `result` には最後のターンの本文だけが入る。それ以前のターンの答えは、`earlier_results`（古い順の文字列の配列）に入る。付くのは、以前のターンで Claude が答えたときだけ〔v2.1.353以降〕。両方を読むには `jq -r '.earlier_results[]?, .result'`。既定の `text` 出力は各ターンの結果を出す（v2.1.295 より前は最後のターンだけ）［A-2026-12-21-9］
- APIの再試行は `system/api_retry` イベントで分かる（`attempt`・`max_retries`・`error` など）［D-claude-code-headless］
- `CLAUDE_CODE_RETRY_WATCHDOG` を設定して利用上限のリセットを待つ間は、`system/api_retry` に `usage_limit`（`resets_at` はUnix秒）が付く〔v2.1.348以降〕［A-2026-12-17-63］
- サブエージェントの本文と思考も流すときは `--forward-subagent-text`（`-p` と `--output-format stream-json` が必要）〔v2.1.211以降〕［D-claude-code-cli-reference、D-claude-code-headless］

### システムプロンプト

- `--append-system-prompt`・`--append-system-prompt-file` は既定のプロンプトに足す。`--system-prompt`・`--system-prompt-file` は既定のプロンプトを丸ごと置き換える［D-claude-code-cli-reference］
- 置き換えると、ツールの使い方・安全上の指示・コーディングの決まりもすべて消える。Claude Code と役割が違うエージェントにするときだけ使う［D-claude-code-cli-reference］
- 足す系と置き換える系は併用できる［D-claude-code-cli-reference］

### 自分で書いていないリポジトリでの実行

- `-p` は信頼確認のダイアログを出さない。設定ファイルのフック、`env`、`apiKeyHelper` などのヘルパー、プロジェクトのスキルのフックと `allowed-tools` は、信頼していないフォルダでも使われる［D-claude-code-permissions］
- `.mcp.json` のサーバーは、`-p` では確認なしで接続される［D-claude-code-permissions］
- `.claude/settings.json` の `permissions.allow` は、信頼していないフォルダでは使われず、標準エラーに警告が出る［D-claude-code-permissions］
- 対策：`--setting-sources user`（プロジェクトの設定と `.mcp.json` を読まない）、`--bare`、`--settings '{"disableAllHooks": true}'`（フックを止める）［D-claude-code-permissions］
- フォルダを信頼すると、そのフォルダのファイルはフックや `apiKeyHelper` の設定でPC上のコマンドを実行できる。自分で書いていないリポジトリを信頼する前に、サブフォルダを含む各 `.claude/` フォルダと `.mcp.json` を読む［A-2026-12-20-11］
- `--bare` でも、プロジェクトの設定ファイルの `env` と `awsAuthRefresh` などのヘルパーは適用される（`apiKeyHelper` は `--settings` からだけ読む）［D-claude-code-permissions］

### 組み込みの /ship・/steward

- `/ship` はブランチにPRがなければ開き、`/code-review` でレビューし、指摘・失敗したチェック・コンフリクトへの対応を続ける。`/steward` はレビューを省いて対応の監視だけを始める［A-2026-11-24-16］
- 必要なもの：v2.1.330 以降、認証済みの GitHub CLI 2.63 以降。git が 2.38 より古いと merge は手動になる。ネイティブ Windows では監視が始まらない［A-2026-11-24-16］
- `/ship` は確認なしでコミット・push・PR作成を本人名で行う。`bypassPermissions` モードでは監視が始まらない。Claude が自律的に動いている間、`gh`・`git` の merge・approve・force-push は止められる［A-2026-11-24-16］

### /code-review

- `/code-review --stack` は、ブランチと、それが積み重なっている先のブランチを1回でレビューし、指摘をブランチごとにまとめる。`--comment` を付けると、各指摘はそのブランチのPRに付く〔v2.1.352以降〕［A-2026-12-17-75］
- ローカルのレビューは、リポジトリの既定ブランチの直下の `REVIEW.md` に従う〔v2.1.333以降〕［A-2026-11-30-13］
- ローカルのレビューは、コミットした変更より上のフォルダにある `REVIEW.md` にも従う〔v2.1.334以降〕［A-2026-12-01-19］
- 端末とクラウドの `/code-review` は、Opus 5.5 と Fable で effort が `max` 未満のとき、見逃したバグを探すことに絞り、軽微な指摘を隠す。表示するには `--include-nits` か `--include-pre-existing` を付ける〔v2.1.348以降〕［A-2026-12-15-11］

### /eval-builder

- `/eval-builder` は、過去にバグを入れたPRを Git 履歴から集めたテストセットに `/code-review` を走らせ、見逃したバグを調べる。見逃しは `REVIEW.md` の規則で埋め、同じセットで再実行して効果を確かめる（公開ベータ）［A-2026-12-13-1］
- 必要なもの：Claude のサブスクリプション（APIキーは非対応なので `ANTHROPIC_API_KEY` を外す）、v2.1.346 以降、テレメトリをオンのまま（`DISABLE_TELEMETRY` などで無効になる）、バグ修正かrevertを含む Git リポジトリの完全なクローン、セッションのモデルが Claude Opus 5 以外、ネイティブ Windows では Git Bash［A-2026-12-13-1］
- テストセットは `.claude/code-review/eval/` に保存される。実行は利用量に数える。スコアを比べるときは、自動更新を止め、モデルとテストセットをそろえる［A-2026-12-13-1］
- Approvals のカスタム分類器は `/eval-builder classifier <名前>` で試せる（`outputs` が `criteria` か `ordinal` の型のとき）［A-2026-12-13-1］

### Managed Agents の limited サンドボックスからの Claude API 呼び出し

- ネットワークが `limited` のクラウドサンドボックス内のコードが `api.anthropic.com` を呼ぶと、Claude API が一部の呼び出しを 400・403・404 で拒否する。拒否は段階的に広がっているので、対象の呼び出しは、まだ通っていてもサンドボックスの外へ移す［A-2026-12-13-2、A-2026-12-13-4、A-2026-12-15-10］
- 別の組織のキーでは、Files API・Messages API・Models API などほとんどの呼び出しが失敗する（ファイルのアップロード・ダウンロードは 404）。どの組織のキーでも失敗するのは、フォールバッククレジットの利用、agents・sessions・environments・deployments の作成と更新、セッションイベントの送信、vault の認証情報の作成と更新、メモリストアの変更など［A-2026-12-13-4］
- 失敗しない例：セッションの組織のキーによる、agents・sessions・environments・deployments の読み取り・アーカイブ、vault の作成・読み取り・更新・削除。マウントされたメモリストア（`/mnt/memory/`）の読み書きもそのまま使える［A-2026-12-13-4］
- 移し方：セッション中に結果が要る呼び出しは、アプリ側で実行して入力を検証する狭いカスタムツールにする。セルフホストのワーカーは自分のインフラで動かす。そのほかは自分のPC・CI・サーバーから呼ぶ［A-2026-12-13-3］
- 別の組織のキーを、セッションの組織のキーや access token に替えて通さない（ツールの設定・承認・予算が効かなくなる）。直すために `unrestricted` ネットワークへ切り替えない。`allowed_hosts` にホストを足しても直らない［A-2026-12-13-3、A-2026-12-13-5］
- 見つけ方：`ANTHROPIC_API_KEY`・`sk-ant-`・`ANTHROPIC_AUTH_TOKEN`・`ANTHROPIC_ENVIRONMENT_KEY` などを、セッションが使うファイル・プロンプト・deployments・vault から検索する。キーの組織は、サンドボックスの外で API を呼び、応答ヘッダー `anthropic-organization-id` で調べる。`/v1/claude_code/routines/` へ送るトークンは試さない（有効なら実行が始まる）［A-2026-12-13-3］
- エラーの文言：`Access restricted by network policy. Contact IT Administrator.`（403）、`Requests sent from a sandbox with restricted network access are not allowed to use this endpoint.`（400）など［A-2026-12-13-5］

### Terraform プロバイダー

- `terraform-provider-anthropic` 0.2.0 では、`effort`・`permission_policy` などの引数・属性はオブジェクトで書く（例：`effort = { high = {} }`）。文字列で設定すると `terraform plan` が止まる［A-2026-12-15-8］
- 文字列との比較はエラーにならず、リソースの変更・破棄・作成を計画しうる。`permission_policy` のない `agent_toolset_20260401` は `always_allow` に緩む更新が出ることがある。apply の前にプロバイダーの変更履歴の手順を行い、plan を読む［A-2026-12-15-8］

### 作業フォルダの追加

- `--add-dir` はファイルへのアクセスを足すだけで、そのフォルダの `.claude/` の設定の大半は読まれない（スキルなどは読まれる）［D-claude-code-cli-reference、D-claude-code-skills］

### API での注意

- `thinking` を指定しなくても思考が走るモデルでは、応答の `text` ブロックの前に `thinking` ブロックが入る。`content[0].text` と決め打ちせず、`type` でブロックを選ぶ［D-platform-fable-5-2-migration］
- ツールを使うループでは、`thinking` ブロックを（空のものも含めて）変えずにツール結果と一緒に送り返す［D-platform-fable-5-2-migration］
- 思考のトークンは出力トークンとして数えられ、`max_tokens` は思考と本文の合計にかかる。小さいと、本文が出る前に `stop_reason: "max_tokens"` で止まる。`max_tokens` を増やすか effort を下げる［D-platform-fable-5-2-migration］
- `claude-fable-5-2` は、拒否のカテゴリ `"cryptanalysis"` も返しうる。`stop_details.category` のカテゴリはすべて処理する［A-2026-12-10-106］
- `claude-opus-5-6`・`claude-sonnet-5-6` は、5.5 より拒否が増えうる。カテゴリは `"bio"`・`"cryptanalysis"`、Opus 5.6 は `"frontier_llm"` も返す［A-2026-12-22-56、A-2026-12-22-59］
- 5.6 の `thinking.display` の既定は `"omitted"` で、`thinking` ブロックの本文は空。要約を見せるときは `"summarized"`、進捗の知らせだけなら `"updates"`（ベータヘッダー `thinking-display-updates-2026-08-18`）にする。`"disabled"`・`"between_tools"` と `display` を併せると400［A-2026-12-22-45、A-2026-12-21-21］
- `thinking.display: "titles"`（ベータ、ヘッダー `thinking-display-titles-2026-12-01`）は、ストリームのリクエストで、思考の要約の代わりに短い状況行を返す。Claude 4 以降のモデルで使え、ヘッダーなしだと400、ストリームでないと `"omitted"` として扱われる。HIPAA 対応の組織でヘッダーを付けると400。タイトルは解析せず、届くまで自前の進捗表示を出す［A-2026-12-21-13、A-2026-12-22-48］
- 5.6 では、`display: "summarized"` の要約が推論の終わった後にまとめて返る（5.5 は推論中に流れる）。ストリームで見せる画面は別の進捗表示を足す。推論中は空の `thinking_delta` が約1秒ごとに届くので、待機の時間切れはどのイベントでも戻す［A-2026-12-21-18、A-2026-12-21-21、A-2026-12-22-56］
- `thinking.type: "between_tools"` を受け付けるのは `claude-sonnet-5-5` だけで、`claude-sonnet-5-6` を含む他のモデルは400。`thinking.type: "enabled"`（`budget_tokens`）は 5.5 以降で400［A-2026-12-22-45、A-2026-12-22-49、A-2026-12-22-57］
- `claude-opus-5-6` の `tool_choice` は `{type: "auto"}` と `{type: "none"}` だけ（`any`・`tool` は400。トークン数の数え上げも同じ）［A-2026-12-22-54］
- 5.6 では `computer_20251124` が400（Bedrock の 5.5 は通る）。`computer_toolset_20260801` を宣言する［A-2026-12-22-56、A-2026-12-22-59］
- 5.6 では、MCP サーバー名に `:` などを含む（例：`localhost:8080`）と400。ASCII の英数字・ハイフン・下線だけにする［A-2026-12-22-56、A-2026-12-22-59］
- 5.6 では、Message Batches の `max_tokens` が上限（128000）を超えるとエラー。`output-300k-2026-03-24` ヘッダーは効かない［A-2026-12-22-54、A-2026-12-22-59］
- 5.6 では、context editing（ベータ）が古いツール結果を消す前の警告が出ない。必要な結果は先に保存する。compaction（ベータ）の要約が切れないよう、`max_tokens` は16,000以上（`xhigh`・`max` では64,000以上）にする［A-2026-12-22-54］
- Sonnet 5.6 の advisor に Sonnet 5.5 を指定すると400［A-2026-12-22-59］
- 履歴は追記だけにする。assistant のターンは、APIが返したとおりに（`thinking` ブロックごと）足す［D-platform-prompting-best-practices］
- `claude-fable-5-2` では、会話の途中で `system`・`tools`・過去のメッセージを変えてから `thinking` ブロックを送り返すと400になる。同じ本文の再送では直らない［D-platform-fable-5-2-migration］
- `claude-opus-5-6`・`claude-sonnet-5-6` も、この確認に落ちると既定で「bound to a different conversation」の400になる（5.5 では通ることがある）。空の `thinking` ブロックを履歴から外すこと、MCP サーバーのツール一覧が変わることでも落ちる。直すときは、指示を足すなら `role: "system"` のメッセージで足し、新しい会話で適用する［A-2026-12-21-18、A-2026-12-21-21、A-2026-12-22-54、A-2026-12-22-57］
- `claude-fable-5-1` でも、2026年8月31日以降の新規アカウントは、`system`・`tools`・過去のメッセージを変えてから `thinking` ブロックを送り返すと400になる。`claude-fable-5-2`・`claude-mythos-5-2` は、`prefix_mismatch_behavior` が未指定ならすべてのアカウントで400［A-2026-09-01-14、A-2026-11-09-13］
- ベータヘッダー `thinking-binding-controls-2026-08-01` を付けると、`thinking.block_binding.prefix_mismatch_behavior` で、この確認に落ちたブロックを拒否する（`error`）か落とす（`drop_block`）かを指定できる。落とされたブロックは応答の `input_transformations` に出る［A-2026-09-01-14、D-platform-fable-5-2-migration］
- 同じベータヘッダーで `input_transformations` に出る `thinking_mismatch_allowed` は、確認に落ちたが適用されずにそのままモデルへ届いたブロック。確認を適用する前に記録して、`system`・`tools`・過去のメッセージを書き換えている箇所を探す［A-2026-09-14-5］
- `claude-fable-5-1`・`claude-mythos-5-1` の `thinking` ブロックは、作ったモデルかそれより新しいモデルにだけ引き継がれる。前のモデルへ送り返すと、APIがそのブロックを落とす［A-2026-09-01-14］
- `claude-fable-5-2`・`claude-mythos-5-2` の `thinking` ブロックは、作ったアカウントか、それに連携したアカウントでだけ使える。保存した会話を再送するときは、そのアカウントから送る［A-2026-11-09-12、D-platform-fable-5-2-migration］
- advisor ツールで実行役を `claude-fable-5-2`・`claude-mythos-5-2` にするときは、advisor をこの2モデルのどちらかにする。ほかは400［A-2026-11-09-13］
- 途中で指示を変えたいときは、`system` を書き換えずに、途中の `role: "system"` メッセージで足す［D-platform-prompting-best-practices、D-platform-working-with-messages］
- effort は `output_config` の `effort` で指定する（例：`output_config={"effort": "high"}`）［D-platform-prompting-best-practices］
- `claude-fable-5-2` と `claude-mythos-5-2` の `tool_choice` は `{type: "auto"}`（既定）と `{type: "none"}` だけが使える［D-platform-fable-5-2-migration］
- `claude-fable-5-2`・`claude-mythos-5-2` では、コンピューター操作のツール `computer_20251124` は400になる（Amazon Bedrock を除く）。`computer_toolset_20260801` を宣言する［A-2026-11-09-13、D-platform-fable-5-2-migration］
- 出力の形を固定したいときは、構造化出力を使うか、形を指示して従わせる。分類は、ラベルを enum にしたツールか構造化出力を使う［D-platform-prompting-best-practices］
- adaptive thinking（`thinking: {"type": "adaptive"}`）は、思考するかどうかと量をリクエストごとに決める。`thinking` ブロックのない応答も扱う。思考の量は `usage.output_tokens_details.thinking_tokens` で見る。effort が `high` 以上だと `max_tokens` を使い切りやすい。長い会話では思考が減りやすい。`tool_choice` で呼び出しを強制すると、応答は思考なしで呼び出しから始まる［A-2026-12-22-31］
- 思考を減らす指示は、Fable 5.2・Sonnet 5.5・Haiku 5.5 では確実に効かない。effort を下げる。Opus 5.6 は、`low`・`medium` で数値だけを求めると計算を飛ばして間違えることがあるので、計算の過程を書かせる。Sonnet 5.6 は、直接答えさせると複数段階の計算を間違えることがある［A-2026-12-22-31］
- `budget_tokens`（`thinking.type: "enabled"`）のコードを移すには、`budget_tokens` を外し、`thinking.type` を `"adaptive"` にして、深さを `output_config.effort` で指定する。effort は予算から換算せず、自分の評価で選ぶ。ベータ `interleaved-thinking-2025-05-14` は外す（adaptive は思考をツール呼び出しの間にも置ける）。移した最初のリクエストはプロンプトキャッシュに当たらない。Opus 4.6・Sonnet 4.6 では `enabled` は動くが非推奨、4.7以降のモデルは400。Opus 4.5・Haiku 4.5 は adaptive がないので `budget_tokens` を残す［A-2026-12-22-1］
- ツールの結果を返すときは、assistant メッセージを `thinking`・`redacted_thinking` ブロックごと元の順序で送る。編集・並べ替え・一部を落とすと400。`thinking` だけ残して `redacted_thinking` を落とすと、ターンが不完全になり400になりうる。ターンの途中で `thinking` の設定を変えるとエラーにならず、その要求は思考オフで処理され、キャッシュも外れる。設定はターンが終わってから変える［A-2026-12-22-47］
- 進捗の知らせ（`thinking.display: "updates"`、ベータ `thinking-display-updates-2026-08-18`）は、ツール呼び出しの直前に別の `thinking` ブロックで返る。付けないとそのブロックは空。出力トークンとして全長で課金される。送り返すときは応答全体を足す。Managed Agents では使えない。対応は Fable 5.2・Mythos 5.2・Fable 5.1・Mythos 5.1・Fable 5・Opus 5.6・Opus 5.5・Sonnet 5.6・Sonnet 5.5。知らせが出ないことも、text ブロックの短い言葉になることもある［A-2026-12-22-41］
- 拡張思考（`thinking.type: "enabled"`、非推奨）の規則：`budget_tokens` は1,024以上で `max_tokens` 未満（外れると400。interleaving を併用すると上限はモデルの文脈窓）。`tool_choice` は `auto`・`none` だけ。`max_tokens: 0` は400でキャッシュの先読みはできない。`budget_tokens` を変えるとキャッシュのメッセージが外れる。`"enabled"` を受け付けるのは Mythos Preview・Opus 4.6・Sonnet 4.6・Opus 4.5・Haiku 4.5 などで、それ以外のモデルは400［A-2026-12-22-2］
- interleaved thinking（ツール呼び出しの間の思考）は adaptive thinking の一部で、既定でオン。ベータ `interleaved-thinking-2025-05-14` が要るのは、非推奨の拡張思考で使う Opus 4.5・Haiku 4.5（Sonnet 4.6 でも効くが非推奨、Opus 4.6 では効果なし）。ツール結果への振り返りが浅いときは effort を上げるか、システムプロンプトで結果ごとに振り返らせる。`max_tokens` は1リクエストごとの上限で、ツールのループ全体は縛らない［A-2026-12-22-39、A-2026-12-22-2］
- 進捗の知らせ：`display: "updates"` をベータ `thinking-display-updates-2026-08-18` なしで送ると、未知の値と同じ400 `invalid_request_error`。Sonnet 5.5 の `type: "between_tools"` はベータなしで同じ動き。知らせは1回のツール呼び出しの前に最大1つで、空のブロックは表示しない。テキストは要約で、全長が出力トークンに数えられ `thinking_tokens` には入らない［A-2026-12-22-42］
- 応答がツール呼び出しや結果の直後に `max_tokens`・`model_context_window_exceeded`・`stop_sequence` で止まると、最後のブロックが、終わらなかった作業の代わりの知らせになることがある。その本文は `"updates"`・`"summarized"` では `This part of the response was interrupted before it finished.`（`"titles"` は同じ文の後に改行、`"omitted"` は空。Resumable Messages ではこのブロックはない）。続けるときは assistant メッセージを変えずに送り、各 `tool_use` に `tool_result` を付けた `user` メッセージを足す。effort が高いほど、ツール呼び出しの連鎖が長いほど知らせは減るので、システムプロンプトで頼む［A-2026-12-22-42］
- `thinking` ブロックを送り返す規則：ツール結果を返すときは進行中のターンの全ブロックが必須。連なったブロックの編集・並べ替え・一部の削除、`user` メッセージの中の `thinking` ブロック、`thinking` ブロックへの `cache_control`、`thinking` ブロックで終わるリクエストは400。`thinking` 型だけを残す実装は `redacted_thinking` を黙って落とし、ターンが壊れる。`thinking` が空文字でも署名があれば有効。他モデルのブロックは送ってよく、読めないものは API が落とす（課金なし。自分で落とすと fallback credit も失う）［A-2026-12-22-44］
- 思考のストリーム：ベータ `thinking-token-count-2026-05-13` を付けると `thinking_delta` に概算の `estimated_tokens` が付く（前回の概算からの増分で、足して合計を出す。課金は `usage` を読む）。5.6 では全 `display` で届く。思考中は空のイベントでストリームが保たれるので、待機の時間切れはどのイベントでも戻す。LiteLLM の OpenAI 形式の経路（`/chat/completions`）は空のイベントを落とし、長い思考で時間切れになりうる：`/v1/messages` を使うか、プロキシで `sse_keepalive_ping_interval_seconds` を `15` にする。`max_tokens`・拒否・エラーで思考が切れると要約はなく、正常終了でも `thinking` が空のことがあるので許す［A-2026-12-22-44］
- 前のターンの `thinking` を既定で残すのは Fable 5.2・Mythos 5.2・Opus 5.6・Sonnet 5.6・Opus 5.5・Sonnet 5.5・Haiku 5.5・Opus 4.5 以降の多くのモデル。Haiku 4.5 と、提供先に残る Sonnet 4.5・Opus 4.1・Opus 4・Sonnet 4 は進行中のターンだけ（ツール結果でない `user` メッセージで前のブロックが外れる）。残るブロックは文脈窓を使い、入力として課金される。今のリクエストの思考は `max_tokens` に数え、出力として課金される［A-2026-12-22-46］
- 入力と `max_tokens` の合計が文脈窓を超えても API は受け付け、上限に達すると `stop_reason: "model_context_window_exceeded"` で止まる［A-2026-12-22-46］
- 思考とキャッシュ：`thinking.type`・`budget_tokens` の変更はメッセージのキャッシュを外す（ツールとシステムはモデルによる）。トップレベルの effort の変更は、Opus 5・Sonnet 5・Fable 5・Mythos 5 とそれ以前のモデルではツール・システム・メッセージが外れうる。それ以外のモデルではメッセージだけ外れうる。`display` の変更と後ろに足す per-message effort は外れない。履歴から `thinking` を落とす・消すと、その位置から後が外れる。長い思考で5分を超えるなら1時間のキャッシュを使う［A-2026-12-22-46］

### 構造化出力（API）

- スキーマは `output_config.format` に `{"type": "json_schema", "schema": {...}}` で渡す。応答は `text` ブロックにJSONで入る。すべての object に `additionalProperties: false` を付け、未対応の機能を外す（残すと400）［A-2026-12-20-5、A-2026-12-20-6］
- JSONとして読むのは `stop_reason` が `end_turn` のときだけ。strict ツールの入力は `tool_use` のときだけ。`max_tokens`（思考のトークンを含む）や `refusal` で止まると、スキーマに合わないことがある。`refusal` は200で、生成したトークンは課金される［A-2026-12-20-8］
- 思考や段階的な推論を求める項目をスキーマに入れると `reasoning_extraction` の拒否になりうる。短い説明を求める［A-2026-12-20-8］
- 5.5以前のモデルでは、文字列の `enum`・`const` は大文字小文字が保証されない（スペースの後の語頭などで違う値が返りうる。エラーも特別な `stop_reason` もない）。大文字小文字を区別せず比べ、大小だけが違う値を enum に並べない。JSON出力と strict ツールの両方に当たる。5.5より後のモデルでは `enum`・`const` はスキーマと正確に一致する［A-2026-12-20-8、A-2026-12-22-29］
- 未対応で400になるもの：再帰スキーマ、`oneOf`（代わりに `anyOf`）、`not`、`type`・`properties` と同じ階層の `anyOf`、競合する `allOf`、外部の `$ref`、`minimum`・`maximum`・`multipleOf`、`minLength`・`maxLength`、0か1以外の `minItems`、`false` 以外の `additionalProperties`［A-2026-12-20-6］
- `pattern` は、後方参照・先読み後読み・`\b`・`\B`・範囲の大きい `{n,m}` に対応しない。複雑だと400になりうる［A-2026-12-20-6］
- キーが分からない object は空の `{}` しか返らない。キーを列挙するか、`key` と `value` を持つ要素の配列にする［A-2026-12-20-6、A-2026-12-20-8］
- 5.5以前のモデルでは、出力のプロパティの順は、必須が先、任意が後（スキーマ内の順は保たれる）。順が大事なら全部を必須にする。5.5より後のモデルでは、JSON出力の必須プロパティは `properties` の順を保ち、任意のプロパティはどの位置にも出うる。strict ツールの入力は順不同なので、値は位置でなくキーで読む［A-2026-12-20-6、A-2026-12-22-29］
- 5.5以前のモデルでは、必須より前に書いた任意プロパティは、入力に値があっても出力から落ちることがある（リクエストは成功する）。すべて必須にして `null` を許すか、任意のものを必須の後ろに並べる。ルートを指す `"$ref": "#"` はAPIが受け付けるが、出力は空か不正な値になる（エラーなし）。ストリームでは後のモデルより細かい単位で届く［A-2026-12-24-1］
- 複雑さの上限（`output_config.format` と `strict: true` のリクエスト全体の合計）：strict ツール20（5.5より後のモデルは256）、任意パラメーター24、`anyOf`・型の配列を使うパラメーター16。超えると400 `Schema is too complex for compilation.`。コンパイルの時間切れは180秒［A-2026-12-20-6、A-2026-12-22-29］
- 複雑すぎるときの対処の順：重要なツールだけ strict にする、任意パラメーターを必須にする、入れ子を平らにする、リクエストを分ける［A-2026-12-20-8］
- スキーマはコンパイルして24時間（最後の利用から）キャッシュされる。初回は遅い。5.5以前のモデルでは、スキーマの構造かツールの集合を変えるとキャッシュが無効になり、`name`・`description` だけの変更では無効にならない。5.5より後のモデルでは `description` の変更でも再コンパイルされ、同じスキーマでも再び起こりうる［A-2026-12-20-6、A-2026-12-22-29］
- `output_config.format` と strict ツール（`strict: true`）は同じリクエストで併用できる。Claude は先に `tool_use` を返すか、JSONの `text` を返すので、ブロックの `type` で分ける［A-2026-12-20-2］
- 多くのSDKのヘルパーは、未対応の制約を外して説明文に足し、`additionalProperties: false` を足し、`format` を対応する一覧に絞り、元のスキーマで応答を検証する（検証するヘルパーのみ）。Java SDK は変換せず、未対応の制約をローカルで拒否する［A-2026-12-20-7］
- 手書きのJSONスキーマは、Python は `transform_schema()`、TypeScript は `jsonSchemaOutputFormat()`（`{ transform: false }` で変換なし。応答は検証しない）、Rust は `anthropic::json_schema::transform()` で変換できる［A-2026-12-20-5］
- 5.5より後のモデル（`claude-opus-5-6`・`claude-sonnet-5-6` など）は、モデルを `model` か `fallbacks` の項目に名指ししたリクエストだけで動く。別名や `fallbacks: "default"` では前のモデルから移らない［A-2026-12-22-29］
- 5.5より後のモデルで出力がスキーマに合わないと、HTTP 200 と `stop_reason: "schema_enforcement_failed"`（`stop_details` は `null`）で止まる。`content` は空か途中で切れ、合わない strict ツールの呼び出しとその後の呼び出しは出ない。Bedrock は400かストリームのエラーになる。課金され、`usage` も付く［A-2026-12-21-17、A-2026-12-22-29、A-2026-12-22-30］
- 5.5より後のモデルへ替える前に、コードで `schema_enforcement_failed` を扱い、SDK を更新する（まれに、構造化出力や strict ツールの応答がこの停止理由で終わる）［A-2026-12-21-30］
- `schema_enforcement_failed` の扱い：応答を捨て、ツール呼び出しを動かさず、会話の履歴に入れない。サーバーツールは動いた後のことがあるので、自分のコードから同じリクエストを再送する（SDK は再試行しない）。再び失敗したら、プロンプトとスキーマの鍵・値が合っているかを確かめ、合っていれば記録するか人に回す。JSONは `end_turn` のときだけ、最後の `text` ブロックから読む［A-2026-12-22-30、A-2026-12-22-29］
- 5.5より後のモデルでは、JSONスキーマ外のキーワード（`nullable`、`x-order` など）の大半が400。`nullable` の代わりに `"type": ["string", "null"]` を使う。`enum`・`const`・`allOf` があるときは `anyOf` の片方にして、もう片方を `{"type": "null"}` にする。入力に値がないかもしれない項目は必須のまま `null` を許す［A-2026-12-22-29］
- 5.5より後のモデルでは、スキーマのコンパイルで429（エラーコード `schema_compilation_rate_limit_exceeded`）か529が返ることがある。待って再試行するか、違うスキーマを減らす。ストリームは `ping` が30秒空くことがあるので、待機の時間切れはそれより長くし、`message_delta` の `stop_reason` を確かめてから使う。`max_tokens` は期待する出力（思考を含む）の約2倍にする［A-2026-12-22-29］

### 拒否時のフォールバック（API）

- サーバー側フォールバック（ベータ）：ベータヘッダー `server-side-fallback-2026-07-01` を付け、`fallbacks` に `"default"`（拒否のカテゴリごとに Anthropic が薦めるモデル。ないカテゴリは拒否のまま）か、最大3つの `{"model": "..."}` を並べる。Claude API と Claude Models on Google Cloud（Anthropic managed）で使える［A-2026-12-22-23］
- `claude-opus-5-6`・`claude-sonnet-5-6` では、`general_harms`・`reasoning_extraction` の拒否は、フォールバックを名指ししても再試行されない。`reasoning_extraction` はプロンプトを変える。`claude-opus-5-5` を並べると、5.6 の拒否を 5.5 で再試行できる［A-2026-12-22-23、A-2026-12-22-56］
- 応答の `usage.iterations` に `fallback_message` があれば、フォールバック先が動いた印。`fallback` ブロックが引き継いだ位置を示す。会話を続けるときは、`fallback` ブロックを残して assistant のターンを送り返し、ベータと `fallbacks` を以後のリクエストにも付ける。バッチ処理・fallback credit・クライアント側のミドルウェアとは併用できない［A-2026-12-22-23］
- フォールバックに使えるモデルは、要求したモデルごとに決まる（`fallbacks` の各項目をその行で確かめる）：Fable 5.2 は `claude-fable-5-1`・`claude-opus-5`・`claude-opus-4-8`、Opus 5.6 は `claude-opus-5-5`・`claude-opus-5`・`claude-opus-4-8`、Opus 5.5 は `claude-opus-5`・`claude-opus-4-8`、Sonnet 5.6 は `claude-sonnet-5-5`・`claude-sonnet-5`、Sonnet 5.5 は `claude-sonnet-5`。Haiku 5.5 にはなく、`fallbacks` に一覧を付けると400、`"default"` では拒否のまま［A-2026-12-22-20］
- 自分で別のモデルへ再試行するときは、`model` を移行先のID、`speed: "fast"` は（移行先に fast mode がなければ）削除、`output_config.effort` は移行先の段階にする。`thinking: {"type": "between_tools"}` を受け付けるのは Sonnet 5.5 だけ。フォールバック先は元のモデルの `thinking` ブロックを読めず、APIが落とす（エラーも課金もない）［A-2026-12-22-20］
- クライアント側フォールバック（ベータ）：SDK のミドルウェアが、拒否されたリクエストを次のモデルで再試行する（SDK の `beta` の Messages メソッドが対象）。カテゴリを見ずに再試行するので `reasoning_extraction` も再試行する。`speed: "fast"` は再試行にも残るので、fast mode のないモデルで失敗しうる。`fallbacks` を付けたリクエストはエラーになる［A-2026-12-22-9］
- クライアント側フォールバックのミドルウェア名：Python `BetaRefusalFallbackMiddleware`、TypeScript `betaRefusalFallbackMiddleware()`、C# `BetaRefusalFallbackHandler`、Go `betafallback.BetaRefusalFallbackMiddleware()`、Java `BetaRefusalFallbackInterceptor`、PHP `RefusalFallbackMiddleware`、Ruby `Anthropic::BetaRefusalFallbackMiddleware`。Rust SDK と `ant` CLI にはない［A-2026-12-22-10］
- クライアント側フォールバックは `stop_reason: "refusal"`（全カテゴリ）だけを再試行する。各再試行は元のリクエストに項目を1つ当てる（項目どうしは積み重ならない）：値ありは置き換え、`null` は削除、省略は元のまま。フォールバック先に合わせた設定の調整はないので、効かない effort や `speed` はそのモデルの400になる（項目に書く）。`thinking` を省いたリクエストはフォールバック先の既定になる（Opus 4.8 は思考なし）。思考を残すにはリクエストに `{"type": "adaptive"}` を付ける［A-2026-12-22-10］
- クライアント側フォールバックの状態（`BetaFallbackState` など）は会話ごとに1つ渡す。ないと毎回、要求したモデルから始まる（Go 以外の SDK は警告を1回出す）。状態は手元のメモリにあり、プロセスをまたぐなら index を保存して新しい状態に入れる。メッセージスレッドは1つのモデルに固定なので、再試行が `thread_fingerprint_mismatch` で失敗する。`thread` なしで送る（ツールランナーは既定でスレッドを使うので切る）［A-2026-12-22-10］
- 拒否の `category` の扱い：`cyber`・`cryptanalysis`・`bio`・`frontier_llm` は無害な依頼ならフォールバック先で再試行する。`reasoning_extraction` はプロンプトを変える（薦めるフォールバック先はない）。`null` は再試行して自前の文面を出す。値は増えうるので、知らない値も処理する。`cyber` と `bio` は、正当な業務が止まるときに各検証プログラムへ申し込める（`bio` のプログラムはクラウド経由では使えない）［A-2026-12-22-19］
- `reasoning_extraction` の拒否は、思考・推論をそのまま・決まった形で出力させる指示で起きる：`<thinking>`・`<reasoning>`・スクラッチパッドの欄、JSON や ツール入力の `reasoning`・`thinking`・`trace` の項目、推論の非公開メモや経過記録、推論の全文の要求。システムプロンプト・スキル・ツールの説明や、前の assistant ターンの例にあっても起きる。理由は短い説明か根拠、行動は要約で頼む。推論そのものを見るときは `thinking: {"type": "adaptive", "display": "summarized"}` で `thinking` ブロックを読む［A-2026-12-22-19］
- Opus 5.6・Sonnet 5.6 は、暗号・数論・計算複雑性・量子アルゴリズムなどの研究を、無関係に見えるものまで `cryptanalysis` で拒否することがある（代数幾何・組合せ論は時々。講義・応用数学・通常の暗号の実装は通る）。Cyber Verification Program はこの拒否を解かない。`fallbacks: "default"` では Opus 5.6 は Opus 5.5 へ、Sonnet 5.6 は Sonnet 5.5 へ振り分けられる［A-2026-12-22-19］
- サーバー側フォールバックの項目の `speed`：リクエストが `speed: "fast"` を付けているとき、項目が未設定なら fast が使えれば fast、なければ標準。`null` は標準（ベータ `server-side-fallback-2026-07-01`）、`"standard"` は標準、`"fast"` は fast だけで、fast mode のないモデルではリクエスト全体が400、上限が0か到達済みなら前の拒否が返る。`fallbacks: "default"` では項目に `speed` を置けない。動いた速度は `usage.speed`（ストリームでは最初のイベントの値のまま）［A-2026-12-22-21］
- クライアント側フォールバックでは、項目の `speed` を `"standard"` でなく `null` にする。fast mode のリクエストで項目が省くと `"fast"` で再試行され、fast mode のないモデルは400。自前の再試行は `speed` を削除する（fast mode があるモデルにだけ残す）。Google Cloud（Google managed）では標準速度のリクエストに `fast-mode-2026-02-01` ベータを付けると400なので付けない。Microsoft Foundry の fast mode は専用のモデルIDで、フォールバック先は `-fast` なしの別のモデルのデプロイにする［A-2026-12-22-21］
- 拒否の検出は `stop_reason: "refusal"`（200）で行い、`content`・`category`・`explanation` では判定しない。`category`・`explanation` は名前のあるカテゴリに当たらないと `null` で、それが最終値。`explanation` は表示用で解析しない。`stop_details` は拒否以外では `null`［A-2026-12-22-22］
- 拒否が出力の途中に来たとき、それまでの `content` は不完全なので捨てる。完全な `tool_use` の後にも来て `stop_reason: "tool_use"` を置き換えるので、拒否された応答のツール呼び出しは動かさない。拒否のあった会話へ同じ依頼を足しても、また拒否される。拒否したターンを消す・言い換える、またはフォールバック先のモデルで続ける（`reasoning_extraction` は前者だけ）。1回のユーザーのターンで拒否が複数出うるので、再試行はリクエストごとに予算を持つ［A-2026-12-22-22］
- フォールバックが動くのは安全装置の拒否だけ。Claude 自身の文での断りは通常の text、入力・著作権の検証は400、レート制限・過負荷・サーバーエラーは 429・529・500で、どれも動かない。Message Batches の拒否は `result.type: "succeeded"` で `stop_reason: "refusal"`。バッチは `fallbacks` を受け付けず、`server-side-fallback` ベータ付きだと作成が400。構造化出力は拒否がスキーマより優先されるので解析の前に `stop_reason` を確かめる。圧縮の要約が拒否されると要約はなく、元のメッセージを残す［A-2026-12-22-22］
- サーバー側フォールバックの `fallbacks` の項目は1〜3個（超えると400）。要求したモデルと互いに別で、要求したモデルの許可されたフォールバック先であること。項目に書けるのは `model`・`max_tokens`・`thinking`・`output_config`・`speed` だけで、他のキーは400。項目の `thinking` に `between_tools` は置けない。各試行は元のリクエストに項目を当てて始まり、試行どうしは引き継がない［A-2026-12-22-25］
- ベータ `server-side-fallback-2026-07-01` では、`output_config.effort`・`task_budget`・`thinking`・`speed` は、項目の値、リクエストの値（フォールバック先が対応するとき）、フォールバック先の既定の順に決まり、非対応でもエラーにならない。`server-side-fallback-2026-06-01` は `"default"` が400、非対応の `thinking`・effort・task budget も400で、項目の `output_config` は丸ごと置き換わる。他の `server-side-fallback` ベータでは `fallbacks` が400［A-2026-12-22-25］
- `fallbacks` と併用できないもの：バッチ処理、fallback credit のトークン、クライアント側ミドルウェア、トークン数の数え上げ。プロンプトキャッシュはモデルごとで、フォールバック先は最初のモデルのキャッシュを読まない。リクエストは全項目のモデルに有効でなければならず、強制できないスキーマがあると、そのモデル以降は試行されず拒否が返る。`fallbacks` は1リクエストだけに効き、ツールが呼ぶ別のモデル呼び出しには引き継がれない［A-2026-12-22-25］
- サーバー側フォールバックで答えたモデルは、最上位の `model` と `usage.iterations` の `fallback_message` で見る。ストリームでは、拒否が出力の前なら `message_start` がフォールバック先、途中なら要求したモデルを示し、続きは同じストリームで来る（受け取った分は取り消されない）。`usage.service_tier`・`inference_geo`・`speed` は最初の試行のもの［A-2026-12-22-26］
- 途中の拒否のストリームの assistant ターンを送り返すとき：`fallback` ブロックと最後の `fallback` より後のブロックは残す。最後の `fallback` より前の `tool_use`（`tool_result` も送らない）・`thinking`・`redacted_thinking`・`connector_text` は外し、`server_tool_use` は結果があれば残す。`fallback` ブロックの位置で `thinking` を検証するので、欠けるか動くと拒否される。`fallback` ブロックは `server-side-fallback` ベータ付きのリクエストでだけ受け付けられる［A-2026-12-22-26］
- フォールバックが動かず前の拒否が返る場合：フォールバック先がレート制限か過負荷、ワークスペースのレート制限が0、既定のルーティングにそのカテゴリの先がない、ストリームでツール呼び出しのブロックが開いている、圧縮の要約が拒否された。スキーマ付きのリクエストで5.5より後のモデルが関わるときは、フォールバック先に強制できないスキーマや、スキーマに合わない出力の後の拒否でも、再試行されない［A-2026-12-22-26］
- スティッキールーティング：フォールバック先が答えた後、同じ `system`・`tools`・メッセージの先頭と同じモデルで `fallbacks` を付けた同じ会話の以後のリクエストは、最後に使われてから約1時間、フォールバック先へ直行する（要求したモデルは動かず課金されない）。ワークスペース内で、ZDR や顧客管理の暗号鍵では記録されず効かない。ベストエフォートなので、要求したモデルが再び動く場合も扱う［A-2026-12-22-26］

### Resumable Messages（API）

- ベータ。長い応答が `max_tokens`・サーバーの時間切れ（`stop_reason: "server_timeout"`）・`pause_turn` で止まったとき、再開トークンを受け取り、続きを別のリクエストで書かせる。1つの assistant のターンを複数のリクエストにまたげる［A-2026-12-22-81、A-2026-12-23-20］
- 使うには、ベータヘッダー `resumption-2026-10-08` と本文の `"resumption": {"type": "enabled"}` を付け、各リクエストをストリームで送る。Claude API では Claude 5 以降と Opus 4.8 が対応する（前のモデルは、サーバーツールの呼び出し・結果の直後でしか止まれない）。クラウドでは対応モデルが少ない［A-2026-12-23-20］
- 止まった応答では、`stop_details.resumption` の `type` が `available` なら `token` を持つ。`content` の完全なブロックを、同じ1つの assistant メッセージ（`messages` の末尾）に足し、`resumption.token` にそのトークンを入れて、同じリクエストを送り直す。`incomplete_content` は表示用で、送り返さない。`available` でなくなるまで繰り返す。各リクエストは別々に課金される［A-2026-12-23-20］
- SDK は `client.beta.messages` に自動で再開するミドルウェア（Python は `Anthropic(middleware=[BetaAutoResumeMiddleware(max_resumes=3)])`）を渡して、再開を任せられる。1回のターンの再開回数の上限を付ける［A-2026-12-23-20］
- 再開のリクエストで変えてよいのは、`max_tokens`・`stream`・`server_timeout_minutes`・`service_tier`・`thread`・`cache_control`・`thinking.block_binding`・`mcp_servers` の認証トークンだけ。ほかのフィールド、ベータヘッダー、完全なブロック、`tools` と `output_config` のJSONキーの順も同じにする。違うと `resumption_request_changed` を返すことがある［A-2026-12-23-16］
- トークンは応答から24時間で失効し、受け取った組織・ワークスペースだけで使える。サイズは増え、リクエストの大きさの上限に数える。サーバーの時間切れは既定60分で、`server_timeout_minutes` に15〜60を入れて短くできる［A-2026-12-23-16］
- strict ツール・出力形式（構造化出力）・一部の `stop_sequences` のリクエストと、圧縮のリクエストは、再開トークンが付かない（`unavailable`）。短い応答にも付かないことがある［A-2026-12-23-16］
- Claude Models on Google Cloud（Anthropic managed）は30分でリクエストが終わりうるので、`server_timeout_minutes` を15〜29にする。Google managed は、すべてのリクエストをストリームで送り、`resumption` を `messages` の後ろに置く。`bedrock-runtime` は InvokeModel だけ（Converse は不可）［A-2026-12-23-16］
- 最後の応答（`available` のトークンがない）では、`stop_reason` を確かめる。`refusal` の応答のツール呼び出しは動かさない。`schema_enforcement_failed` の応答は捨てる［A-2026-12-23-20］
- 拒否で止まった応答の `stop_details.resumption` が `available_on_other_model` なら、5分以内に別のモデルが続きを引き継げる。`resumption.token` にトークン、`model` に fallback credit の再試行が許すモデルを入れ、`fallbacks` は外す。`messages` の末尾に拒否された応答の完全なブロックを足すと引き継ぎ（応答は `fallback` ブロックで始まる）、足さないと最初からやり直す（サーバーツールが再び動きうる）。`unavailable` はトークンなし。`max_tokens`・時間切れで止まったターンの再開が拒否されたときは常に `unavailable` で、最初からやり直す［A-2026-12-23-15］
- Resumable Messages をサーバー側フォールバックと併用するとき：完全なブロックは `content` に残し、`incomplete: true` で閉じたブロックは外す（`fallback` ブロックがその `index` を取る）。止まったターンの再開は `model` と `fallbacks` を同じにし、止まったモデルが続ける。再開のリクエストはフォールバックしない。引き継いだ後は `fallback` ブロックを含む完全なブロックを受け取ったまま送り返し、ベータ `resumption-2026-10-08` を以後も付ける。API は `fallback` の前の結果のない `tool_use` を飛ばすので、動かさない［A-2026-12-23-15］
- 止まった応答のフィールド：`content` は完全なブロックだけ（空もある）、`incomplete_content` は未完のブロックを `incomplete_text` のような型で表示用に示す（送り返さない）、`stop_details.resumption` は `available`（`token` つき）・`unavailable`・`available_on_other_model`。型は増えうるので `available` かどうかで判定する。有効にすると全応答に `stop_details` が付く［A-2026-12-23-17］
- トークンのない最後の応答：`end_turn` はターンの終わり、`tool_use` は応答の `content` を assistant メッセージに足してツールを動かす、`refusal` は動かさない、`schema_enforcement_failed` は捨てる、`model_context_window_exceeded` は会話を短くして最初からやり直す［A-2026-12-23-17、A-2026-12-23-19］
- 再開のストリーム：未完のブロックは `content_block_stop` の `incomplete: true` で分かり、`content` から外す（ストリームでは `incomplete_content` は埋まらない）。再開の応答は未完のブロックを先頭から再送し、すでに出した出力の `content_block_delta` には `replayed: true` が付く。表示では飛ばすが、ブロックの組み立てには使う。各応答は `index` 0 から始まる［A-2026-12-23-17］
- Resumable Messages と他の機能：SDK のフォールバックミドルウェアは、有効にしたリクエストでエラーを返す（サーバー側フォールバックを使う）。自動再開はトークン数の数え上げ・Message Batches・ヘルパーなしの `thread` 付きリクエスト・フォールバックミドルウェアには効かない。Message Batches では有効にしても無効のまま動き、トークンを送ると `resumption_token_unusable` で失敗する［A-2026-12-23-18］
- 止まったターンの中のクライアントツールは、完全な `tool_use` を `tool_result` なしで他の完全なブロックと送り返す。`stop_reason` が `tool_use` になったら、ターンのすべての応答の呼び出し（飛ばされたものを除く）を動かし、1つの `user` メッセージに `tool_result` を並べる（`resumption` は有効のまま、トークンは入れない）。`container` を返した応答があれば、最新のコンテナIDを各再開に送る［A-2026-12-23-18］
- メッセージスレッドで再開するときは、`messages` を空にし、`thread: {"type": "continue", "previous_message_id": ...}` とトークンを送り（`system`・`tools` は入れない）、ベータ `message-threads-2026-08-12` と `resumption-2026-10-08` を毎回付ける。スレッドのサーバー保存はトークンより先に失効するので、会話と完全なブロックは手元にも持つ。`thread_` のエラーは、全体の会話を新しい作成リクエストか `thread` なしで送る［A-2026-12-23-18］
- Resumable Messages のエラーは400 `invalid_request_error` で、`error.details.error_code` に出る：`resumption_request_changed`（フィールド・ベータヘッダー・ブロックの違い、`max_tokens` の不足、キーの順の違い。直して同じトークンで送る）、`resumption_token_invalid`（壊れたか未発行のトークン。変えずに送る）、`resumption_token_unusable`（期限切れか範囲外。範囲内で送り直すか、トークンなしで続ける）、`resumption_token_required`（サーバーツールの呼び出し・結果か未完の `thinking` で終わるのにトークンがない、または fallback credit のトークンだけで再開トークンがない。fallback credit は再開なしのリクエストの再試行にだけ使う）［A-2026-12-23-19］
- 再開のリクエストが429・5xx・ストリームの `error` イベントで失敗するか、応答が来ないときは、同じトークンで送り直す（529 の `resumption_token_check_unavailable` も同じ）。送り直しはそのたびに課金され、サーバーツールが再び動きうる。トークンは応答の最後にだけ届くので、最初のリクエストの接続が切れた分は再開できない［A-2026-12-23-19］
- トークンがないときの手：再試行（以前のトークンとブロックで。期限内だけ）、最初からやり直す（トークンもブロックもなし）、`user` メッセージで続けさせる。続けさせる前に、各 `tool_use` に `tool_result` を付け、結果のない `server_tool_use`・`mcp_tool_use` のブロックと、後に呼び出しも `fallback` もない `connector_text` を外す。未完のテキストを見せたいときは末尾の `text` ブロックに写す［A-2026-12-23-19］

### 非同期ツール（Messages API）

- 数分かかるカスタムツールの呼び出しには、最初の結果を `tool_result` の `status: "running"` で即座に返す。Claude は他の作業や利用者への返答を続け、結果が出たら後続の `user` メッセージに同じ `tool_use_id` の `tool_result` を足す。型が要るときは SDK を最新版にする［A-2026-12-09-20、A-2026-12-10-4、A-2026-12-10-6］
- `status` は `running`・`completed`・`failed`。`status` を付けない最初の結果は最終結果で、以後その呼び出しに結果は送れない。`status` と `is_error` は同じブロックに付けられない（失敗は `status: "failed"` と空でないテキストの `content`）［A-2026-12-10-6、A-2026-12-10-1］
- 待機ツール `{"type": "wait_20261101", "name": "wait"}`（任意で `max_wait_seconds` を1〜86400）を最初のリクエストの `tools` に宣言し、`tools` を送る以後のリクエストにも残す。`running` の結果や遅れた結果を含む `messages` に宣言がないと400［A-2026-12-10-6、A-2026-12-10-1］
- 名前が `wait` のカスタムツールは待機ツールではなく、同じ `tools` には置けない（名前を変える）［A-2026-12-10-6、A-2026-12-10-1］
- Claude が `wait` を呼んだら、通常の `tool_result` で答える。running の呼び出しがあり、かつ同じ応答にほかのツール呼び出しがないときに限り、結果が届く・利用者が発言する・時間切れになるまで答えを保留してよい（それ以外は保留せずすぐ答える）。API は待ち時間を測らないので、上限はアプリ側で決める［A-2026-12-10-6、A-2026-12-10-4］
- Claude が `end_turn` で終えても、running の呼び出しがある間はループを止めず、結果を待って `user` メッセージで送る［A-2026-12-10-6］
- 非同期にできるのは、リクエストで定義したカスタムツールの呼び出しだけ。サーバーツール・MCP コネクタ・Anthropic スキーマのクライアントツール（bash・text editor・memory・computer use）・待機ツール・プログラムからの呼び出し（programmatic tool calling）・`tool_reference` を含む結果は非同期にできず、`running` を返すと400。遅いコマンドはカスタムツールにする［A-2026-12-10-6、A-2026-12-10-1］
- 呼び出しが終わった後も、そのツールの定義を後続のリクエストに残す（消すと400）。使わせたくないときは定義を残して `tool_removal`（ベータ）で外す［A-2026-12-10-6、A-2026-12-10-3］
- 1つのメッセージに、1つの呼び出しの結果は1つだけ。同じ呼び出しの2つの結果の間には Claude の応答が要る。`tool_result` は他の内容より前に置く［A-2026-12-10-6、A-2026-12-10-1］
- 組み合わせの制限：`compaction` パラメーター（オンデマンドの圧縮）は、`running` や遅れた結果を含む `messages` で400（`compact_20260112` のしきい値での圧縮は使える）。バッチ処理は `errored` で終わる。SDK のツールランナーは使えず、Messages API を直接呼ぶ［A-2026-12-10-1、A-2026-12-10-3］
- 非対応のモデル・非対応モデルを含む `fallbacks`・非対応モデルの advisor・HIPAA 対応を有効にした組織は400。対応モデルは `claude-fable-5-2`・`claude-opus-5-5`・`claude-sonnet-5-5`・`claude-haiku-5-5`・`claude-opus-4-8` など。提供先ごとに違う（Microsoft Foundry の Azure 版には `claude-fable-5-2` がない）ので、一覧で確かめる［A-2026-12-10-1、A-2026-12-10-3、A-2026-12-10-4］
- メッセージスレッド（ベータ）では、待機ツールを作成リクエストで宣言する（続きのリクエストは `tools` を送れない）。遅れた結果を送る続きのリクエストは404 `thread_not_found` を返すことがあるので、手元の会話から作成リクエストで作り直す［A-2026-12-10-3］
- 途中で止めるときは、`status: "failed"` の結果で呼び出しを終わらせる。結果を送らないと、再送した会話で最新の結果が `running` のままになり、Claude が来ない結果を待つ。この結果は作業自体は止めないので、止める処理は自分のコードで行う［A-2026-12-10-7］
- ツールの出力はすべて信頼しない（外部のメール・チケット・ログ・取得したページの文章を含みうる）。デプロイ・返金・支払いのように承認や確認が要る操作は、アプリのコードで強制する（承認の記録がなければ `status: "failed"` を返す）。Claude の読み取りに任せない［A-2026-12-10-5］
- 結果だけを送る `user` メッセージを、危険な呼び出しの承認として扱わない［A-2026-12-10-5］
- `claude-haiku-5-5` では、届いた結果を単独のリクエストで送り、利用者の文は Claude の応答の後に送る（同じメッセージに入れると結果が無視されやすい）［A-2026-12-10-6］

## 使わないもの

- 使わない：`temperature`・`top_p`・`top_k`（代わりに指示文で調整する）。APIバージョン `2026-10-21` では、どのモデルでも400。それより前のAPIバージョンでも、4.7以降のモデルは既定以外の値で400［D-platform-api-versioning、D-platform-model-deprecations、D-platform-working-with-messages］
- 使わない：assistant メッセージ末尾のプリフィル（代わりに構造化出力かシステムプロンプトの指示）。受け付けるかはAPIバージョンでなくモデルで決まる。4.5以前のモデルは、提供終了でない限り受け付け、それ以外のモデルは400。会話の途中に assistant メッセージを入れることは影響を受けない。非推奨の `claude-opus-4-5` と提供終了の `claude-sonnet-4-5` の推奨の置き換え先は、プリフィルを受け付けない［A-2026-11-25-9、A-2026-11-26-27、A-2026-11-30-5、D-platform-prompting-best-practices］
- 使わない：`thinking` の `budget_tokens`（代わりに effort。上限は `max_tokens` で切る）。4.7以降のモデルで400、Opus 4.6 と Sonnet 4.6 では非推奨［D-platform-prompting-best-practices、D-platform-models-overview］
- 使わない：`thinking: {type: "disabled"}`（代わりに effort を `low` にする）。`claude-fable-5-2`・`claude-mythos-5-2`・`claude-opus-5-5`・`claude-opus-5-6`・`claude-sonnet-5-5`・`claude-sonnet-5-6` で400。`claude-haiku-5-5` は `high` 以下の effort でだけ受け付ける［D-platform-fable-5-2-migration、A-2026-12-22-45、A-2026-12-22-49］
- 使わない：`claude-fable-5-2`・`claude-mythos-5-2`・`claude-opus-5-6` での `tool_choice` の `{type: "any"}`・`{type: "tool", name: "..."}`（代わりに `{type: "auto"}`）。400［D-platform-fable-5-2-migration、A-2026-12-22-54］
- 使わない：`claude-sonnet-4-5-20250929`・日付なしの `claude-sonnet-4-5`（代わりに `claude-sonnet-5-6`）。2026年11月30日に提供終了し、Claude API へのリクエストはエラーになる。他のプラットフォームに当たる日付は、非推奨のページの Overview で確かめる。提供終了後、Claude Code は `There's an issue with the selected model` で始まるエラーを出し、フォールバックのモデル列を設定していれば次のモデルへ切り替わる。移行は Claude Sonnet 5.6 の移行ガイドの「Migrating from Sonnet 4.5」を読む［A-2026-12-22-77、A-2026-11-30-5、A-2026-12-01-11、A-2026-12-01-10、A-2026-11-19-16］
- 使わない：`claude-opus-4-5-20251101`・日付なしの `claude-opus-4-5`（代わりに `claude-opus-5-6`。その30日のデータ保持の要件を満たせない組織は `claude-opus-5-5`）。2026年11月23日に非推奨となり、Claude API での提供終了は2027年1月22日。移行は Opus 5.6 の移行ガイドの「Migrating from Claude Opus 4.5」を読む（変更の大半は Opus 5.5 にも当たる）。Claude Code や他のプラットフォームに当たる日付は、非推奨の表の Overview で確かめる［A-2026-12-22-77、A-2026-12-22-64、A-2026-11-23-7、A-2026-11-24-46］
- 使わない：`claude-opus-4-8` への `speed: "fast"`（代わりに `speed` を外す。fast mode を続けるなら `claude-opus-5-5`）。エラーになる［A-2026-11-30-9］
- 使わない：`claude-mythos-preview`（非推奨。提供終了日は未発表）［D-platform-model-deprecations］
- 使わない：提供終了のモデル。`claude-opus-4-1-20250805`・`claude-opus-4-20250514`（代わりに `claude-opus-4-8`）、`claude-sonnet-4-20250514`・`claude-3-7-sonnet-20250219`（代わりに `claude-sonnet-5-5`）、`claude-3-5-haiku-20241022`・`claude-3-haiku-20240307`（代わりに `claude-haiku-4-5-20251001`）［D-platform-model-deprecations］
- 使わない：`--enable-auto-mode`（代わりに `--permission-mode auto`）。v2.1.111 で削除［D-claude-code-cli-reference］
- 使わない：`--remote`（代わりに `--cloud`）。非推奨の別名［D-claude-code-cli-reference］
- 使わない：`.claude/commands/` への新規作成（代わりにスキル）。古い形式で、既存のファイルは動き続ける［D-claude-code-skills］
- 使わない：指示文での大文字・IMPORTANT の強調、「最後までやれ」「怠けるな」の念押し（代わりに、曲げられない決まりはフックか deny ルール、完了は確認手段で担保する）［D-claude-code-best-practices］
