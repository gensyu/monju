# Vault 運用規約（nas-wiki／monju）

リポジトリのワークスペース名は **monju**、CLI パッケージ名は **nas-wiki** です。本ドキュメントは Obsidian Vault 内の **`30_Decisions` / `40_Learnings`** に置く知識ノートの共通ルールです（`nas_wiki taxonomy` が `20_Taxonomy/By_Domain.md` を更新する際、この frontmatter を解釈します）。

## 集合知のゴールと境界

- **第 1 ゴール**: 個人の「第二の脳」。チーム公開や外向き公開はスコープ外でよく、将来伸ばす場合は別途マスキング・公開単位を定める。
- **主戦場**: **自分専用のパイプライン（README の「用途」参照）**。OSS として一般向けに広げる場合は README の別節を参照。

## ドメイン（メカ／エレキ／ソフト／横断）

知識ノートの **必須** frontmatter:

- `domain`: 次のいずれか  
  - `mech` — 機械・構造・加工・組立など  
  - `elec` — 回路・基板・配線・EMC・電源など  
  - `soft` — ファーム・ミドルウェア・ビルド・ログ解析など  
  - `cross` — 複数ドメインにまたがる事象（仕様のつながり・原因と対策が別レイヤーなど）

`domain: cross` のときは **推奨**: `touched` に関係する軸を列挙する（例: YAML リスト `touched: [mech, elec, soft]`）。

タグで代用する場合は `#domain/mech` のように **domain を重複定義しない**（frontmatter を正とする）。

## ノート種別（`type`）

| `type` | 置き場所の目安 | 内容 |
|--------|----------------|------|
| `evolution` | `40_Learnings` | いつ・何が・なぜ変わったか（代替案・採用理由・ロールバック条件） |
| `incident` | `40_Learnings` | 課題解決・インシデント（下記の症状層／真因層） |
| `decision` | `30_Decisions` | 軽量 ADR（文脈・決定・結果・ステータス） |

## 共通 frontmatter（案）

```yaml
type: evolution   # evolution | incident | decision
domain: mech      # mech | elec | soft | cross
status: draft     # draft | adopted | superseded（decision / evolution で使用）
related_projects: []  # プロジェクトノートの project_id やリンク先
tags: []
```

## インシデント系（`type: incident`）

症状が表れたレイヤーと根本因のレイヤーが違うことが多いため、本文に次の見出しを推奨:

- **症状が見えたレイヤー**（`symptom_layer` 相当: 例 メカ振動として観測、との一行を frontmatter に入れてもよい）
- **根本原因のレイヤー**（`root_cause_layer` 相当）
- 環境・仮説・試したこと・効いた打ち手・再発防止

（必要なら frontmatter に `symptom_layer` / `root_cause_layer` を短い文字列で入れ、本文を詳細にする。）

## プロジェクトノート（`10_Projects`）

`nas_wiki inventory` が生成するプロジェクトノートは従来どおり。知識ノートから `[[10_Projects/...]]` や `related_projects` で双方向にリンクする。

## 参照

- `nas_wiki taxonomy` … `20_Taxonomy/By_Domain.md` を再生成（`30_Decisions`・`40_Learnings` の `domain`）
- テンプレート: `90_Templates/Evolution.md` など
