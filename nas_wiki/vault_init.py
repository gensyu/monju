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
            "- [[20_Taxonomy/Dashboard|分類]]\n",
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
            "---\n",
            encoding="utf-8",
        )

    tax = root / "20_Taxonomy" / "Dashboard.md"
    if not tax.is_file():
        tax.write_text(
            "---\n"
            "title: 分類\n"
            "---\n\n"
            "# 分類\n\n"
            "- [[20_Taxonomy/By_Priority|優先度別]]\n"
            "- [[20_Taxonomy/By_Year|年度別]]\n"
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
