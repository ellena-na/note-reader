---
name: note-reader
description: note.com の記事・検索・クリエイター・新着を、ログインなしで読む。noteのURLを渡された時、note記事を調べる時、クリエイターの記事一覧が要る時に使う。
---

# note-reader

`scripts/noteread.py`（標準ライブラリのみ・ログイン不要・読み取り専用）で note.com を読む。

## 使い方

```sh
python3 scripts/noteread.py read <記事URLまたはkey>   # 本文をテキスト化
python3 scripts/noteread.py search <キーワード> --size 10
python3 scripts/noteread.py user <urlname>            # クリエイターの記事一覧
python3 scripts/noteread.py new --per 10              # 新着
python3 scripts/noteread.py status                    # 疎通確認
```

- 構造化して処理したい時は `--json` を付ける。
- 有料記事は本文が返らない（その旨が表示される）。回避策は使わない。
- 失敗したら、まず `status` でどの経路が落ちているか確認する。検索が空でも「存在しない」と断定しない。
- 取得した本文は要約・引用の範囲で使い、全文の再配布はしない。
