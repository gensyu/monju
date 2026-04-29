---
title: Vault 運用規約
tags: [nas-wiki, system]
---

**正本:** リポジトリ直下の `docs/VAULT_CONVENTIONS.md`（本ノートは Obsidian 内用のサマリ）。

## ドメイン（必須）

`domain`: **`mech`** | **`elec`** | **`soft`** | **`cross`**

- `cross` のときは `touched: [mech, elec]` など関係軸を推奨

## 置き場所

- **`30_Decisions`** — `type: decision`（軽量 ADR）
- **`40_Learnings`** — `type: evolution` または `type: incident`

## インシデント

本文に **観測した症状のレイヤー** と **根本原因のレイヤー** を分けて書く。frontmatter に `symptom_layer` / `root_cause_layer` を短く入れてもよい。

## 一覧

`nas_wiki taxonomy` 実行後、[[20_Taxonomy/By_Domain]] でドメイン別一覧を確認できる。
