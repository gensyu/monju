from __future__ import annotations

from pathlib import Path

from nas_wiki.config import default_config_path

# 既定の config.yaml 本文（初回 init で書き込む）
DEFAULT_CONFIG_YAML = """# nas-wiki — Vault 側設定（`nas_wiki init` で生成）
# インベントリで上書きする場合は 99_System/config.yaml を編集

inventory:
  project_depth: 2
  # 走査ルートから N 階層下を「1 プロジェクト」とする（例: Sample/SJ000-099/ProjName）

ollama:
  base_url: "http://127.0.0.1:11434"
  model: "llama3.2"
  max_file_bytes: 512000
  max_sample_files: 12
"""


def ensure_vault(vault: Path, *, force_config: bool = False) -> None:
    """Obsidian Vault のディレクトリと土台ノートを作成する。"""
    root = vault.resolve()
    subdirs = (
        "00_Index",
        "10_Projects",
        "20_Taxonomy",
        "20_Taxonomy/Tax-Year",
        "20_Taxonomy/Tax-Tech",
        "20_Taxonomy/Tax-Dept",
        "20_Taxonomy/Tax-Client",
        "30_Decisions",
        "40_Learnings",
        "90_Templates",
        "99_System",
    )
    for s in subdirs:
        (root / s).mkdir(parents=True, exist_ok=True)

    cfg = default_config_path(root)
    if not cfg.is_file() or force_config:
        cfg.write_text(DEFAULT_CONFIG_YAML, encoding="utf-8")

    dashboard = root / "00_Index" / "Dashboard.md"
    if not dashboard.is_file():
        dashboard.write_text(
            "---\n"
            "title: ダッシュボード\n"
            "---\n\n"
            "# Wiki トップ\n\n"
            "- [[00_Index/Projects|プロジェクト一覧]]\n"
            "- [[20_Taxonomy/Dashboard|分類]]（優先度・年度・ドメイン）\n"
            "- [[99_System/VAULT_CONVENTIONS|Vault 運用規約]]\n",
            encoding="utf-8",
        )

    tpl = root / "90_Templates" / "Project.md"
    if not tpl.is_file():
        tpl.write_text(
            "---\n"
            "project_id: \n"
            "source_path: \n"
            "display_name: \n"
            "status: closed\n"
            "priority: P2\n"
            "tags: [project]\n"
            "domain: ''\n"
            "---\n",
            encoding="utf-8",
        )

    tpl_evo = root / "90_Templates" / "Evolution.md"
    if not tpl_evo.is_file():
        tpl_evo.write_text(
            "---\n"
            'title: ""\n'
            "type: evolution\n"
            "domain: mech\n"
            "status: draft\n"
            "related_projects: []\n"
            "tags: [evolution]\n"
            "---\n\n"
            "# （変遷タイトル）\n\n"
            "## いつ・対象\n\n-\n\n"
            "## 変更内容\n\n-\n\n"
            "## 動機\n\n-\n\n"
            "## 代替案と採用理由\n\n-\n\n"
            "## ロールバック条件\n\n-\n\n"
            "## 関連リンク\n\n"
            "- プロジェクトノート:\n",
            encoding="utf-8",
        )

    tpl_inc = root / "90_Templates" / "Incident.md"
    if not tpl_inc.is_file():
        tpl_inc.write_text(
            "---\n"
            'title: ""\n'
            "type: incident\n"
            "domain: cross\n"
            'symptom_layer: ""\n'
            'root_cause_layer: ""\n'
            "related_projects: []\n"
            "tags: [incident]\n"
            "touched: []\n"
            "---\n\n"
            "# （事象タイトル）\n\n"
            "## 症状・観測（symptom）\n\n"
            "- **症状が見えたレイヤー**（symptom_layer 相当）:\n\n"
            "## 根本原因（root cause）\n\n"
            "- **根本原因のレイヤー**（root_cause_layer 相当）:\n\n"
            "## 環境\n\n-\n\n"
            "## 仮説と試したこと\n\n-\n\n"
            "## 効いた打ち手\n\n-\n\n"
            "## 再発防止\n\n-\n\n"
            "## 関連リンク\n\n"
            "- プロジェクトノート:\n",
            encoding="utf-8",
        )

    tpl_dec = root / "90_Templates" / "Decision.md"
    if not tpl_dec.is_file():
        tpl_dec.write_text(
            "---\n"
            'title: ""\n'
            "type: decision\n"
            "domain: soft\n"
            "status: draft\n"
            "related_projects: []\n"
            "tags: [decision]\n"
            "---\n\n"
            "# （決定の短いタイトル）\n\n"
            "## 文脈\n\n-\n\n"
            "## 決定\n\n-\n\n"
            "## 結果（事後記入）\n\n-\n\n"
            "## ステータス\n\n"
            "- `draft` / `adopted` / `superseded`\n\n"
            "## 関連リンク\n\n"
            "- プロジェクトノート:\n",
            encoding="utf-8",
        )

    conventions = root / "99_System" / "VAULT_CONVENTIONS.md"
    if not conventions.is_file():
        conventions.write_text(
            "---\n"
            "title: Vault 運用規約\n"
            "tags: [nas-wiki, system]\n"
            "---\n\n"
            "**正本:** リポジトリ直下の `docs/VAULT_CONVENTIONS.md`（本ノートは Obsidian 内用のサマリ）。\n\n"
            "## ドメイン（必須）\n\n"
            "`domain`: **`mech`** | **`elec`** | **`soft`** | **`cross`**\n\n"
            "- `cross` のときは `touched: [mech, elec]` など関係軸を推奨\n\n"
            "## 置き場所\n\n"
            "- **`30_Decisions`** — `type: decision`（軽量 ADR）\n"
            "- **`40_Learnings`** — `type: evolution` または `type: incident`\n\n"
            "## インシデント\n\n"
            "本文に **観測した症状のレイヤー** と **根本原因のレイヤー** を分けて書く。\n"
            "frontmatter に `symptom_layer` / `root_cause_layer` を短く入れてもよい。\n\n"
            "## 一覧\n\n"
            "`nas_wiki taxonomy` 実行後、[[20_Taxonomy/By_Domain]] でドメイン別一覧。\n",
            encoding="utf-8",
        )

    tax = root / "20_Taxonomy" / "Dashboard.md"
    if not tax.is_file():
        tax.write_text(
            "---\n"
            "title: 分類\n"
            "---\n\n"
            "# 分類\n\n"
            "- [[20_Taxonomy/By_Priority|優先度別]]（プロジェクト）\n"
            "- [[20_Taxonomy/By_Year|年度別]]（プロジェクト）\n"
            "- [[20_Taxonomy/By_Domain|ドメイン別]]（30_Decisions／40_Learnings）\n"
            "- Tax-Year, Tax-Tech ノート（必要に応じて作成）\n",
            encoding="utf-8",
        )

    byp = root / "20_Taxonomy" / "By_Priority.md"
    if not byp.is_file():
        byp.write_text(
            "---\n"
            "title: 優先度別\n"
            "---\n\n"
            "# 優先度別\n\n"
            "[[00_Index/Projects]] の一覧を参照。frontmatter の `priority`（P0/P1/P2）で手動分類可能。\n",
            encoding="utf-8",
        )

    byy = root / "20_Taxonomy" / "By_Year.md"
    if not byy.is_file():
        byy.write_text(
            "---\n"
            "title: 年度別\n"
            "---\n\n"
            "# 年度別\n\n"
            "各プロジェクトの frontmatter `years` を埋めたら、手動でリンクを集約できます。\n",
            encoding="utf-8",
        )
