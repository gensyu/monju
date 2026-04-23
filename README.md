# nas-wiki

NAS 上のプロジェクトを Obsidian Vault へ一覧化し、必要に応じてローカル LLM（Ollama）で要約するためのツールです。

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

---

詳細はリポジトリ内の `nas_wiki` ドキュメントやプランに従います。
