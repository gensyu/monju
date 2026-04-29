# nas-wiki

NAS 上のプロジェクトを Obsidian Vault に一覧化し、必要に応じてローカル LLM（Ollama）で要約するためのツールです。

**命名:** 開発用ワークスペースディレクトリ名は **`monju`**、Python パッケージおよび CLI は **`nas-wiki`**（`uv run nas_wiki`）です。

## このリポジトリの主戦場

- **パイプライン個人利用（第二の脳）** が第 一。運用規約・テンプレは [docs/VAULT_CONVENTIONS.md](docs/VAULT_CONVENTIONS.md) を正とします。
- 一般向け OSS として広げる場合は、サンプル Vault・セットアップ手順・CI を別途強化してください。

## 環境（UV）

[UV](https://docs.astral.sh/uv/) で依存関係を管理します。

```bash
# プロジェクトルートで仮想環境を作り、依存を同期
uv sync

# パッケージを編集可能モードで入れる（開発時）
uv sync --all-extras
```

`uv` が未導入の場合は[公式手順](https://docs.astral.sh/uv/getting-started/installation/)を参照してインストールしてください。

## 実行

```bash
# 推奨: エントリポイント（pyproject の [project.scripts]）
uv run nas_wiki --help

# またはモジュール実行
uv run python -m nas_wiki --help
```

### 例

```bash
uv run nas_wiki init ./WikiVault
uv run nas_wiki inventory ./Sample ./WikiVault
uv run nas_wiki taxonomy ./WikiVault
uv run nas_wiki summarize ./WikiVault --limit 10
```

`taxonomy` はプロジェクト別（優先度・年度）に加え、知識ノート置き場 `30_Decisions` / `40_Learnings` の **`domain`** 別一覧 `20_Taxonomy/By_Domain.md` も生成します。

## Vault の見える化（変遷・課題解決・決定）

- 規約の全文: [docs/VAULT_CONVENTIONS.md](docs/VAULT_CONVENTIONS.md)
- Vault 内サマリ: `WikiVault/99_System/VAULT_CONVENTIONS.md`（Obsidian で開く）
- テンプレ: `WikiVault/90_Templates/` の `Evolution` / `Incident` / `Decision`

## 集合知のゴールと境界（現状）

- **第 1 ゴール**は **個人の第二の脳**。チーム共有や公開リポジトリ外向きドキュメント化は、この README の「主戦場」と矛盾する場合は運用側の判断で後追いしてください。

## 実運用チェック

- [docs/DOGFOOD_CHECKLIST.md](docs/DOGFOOD_CHECKLIST.md)（1 週間のドッグフード）
- [docs/ROADMAP_PAIN.md](docs/ROADMAP_PAIN.md)（不満リスト → 優先度付け）

## 開発ツール（任意）

`ruff` や各種ドキュメント抽出ライブラリ（PDF/Office系）は **dev グループ**に入れています。

```bash
uv sync --group dev
uv run --group dev ruff check nas_wiki
uv run --group dev ruff format nas_wiki
```

## Python バージョン

`requires-python` は `pyproject.toml` の通り（3.11 以上）です。必要に応じて:

```bash
uv python install 3.12
```
