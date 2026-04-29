# nas-wiki 運用ドッグフード（1 週間）

`inventory` → `taxonomy` →（必要なら）`summarize` を回したあと、項目を埋めて優先度を付ける。

## 毎日（5 分）

- [ ] キュー（`99_System`）の状態は想定どおりか
- [ ] 変遷／インシデント／決定を **1 件でも** `30_Decisions` または `40_Learnings` に追記したか

## 週 1 回

- [ ] `nas_wiki taxonomy` のあと `WikiVault/20_Taxonomy/By_Domain.md` が期待どおりか（`domain` 未設定が多すぎないか）
- [ ] [docs/VAULT_CONVENTIONS.md](VAULT_CONVENTIONS.md) に反していない運用ミスがないか
- [ ] キュー／キャッシュ再実行時の気になる点は [ROADMAP_PAIN.md](ROADMAP_PAIN.md) にメモしたか

## 振り返り

不満・バグ体感を [docs/ROADMAP_PAIN.md](ROADMAP_PAIN.md) に追記し、`summarize` や抽出の優先順位決めに使う。
