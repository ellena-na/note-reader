# note-reader

AIエージェントに note.com を読ませるための、ログイン不要の軽量リーダーです。

- 単一のPythonファイル（標準ライブラリのみ、依存なし）
- ログイン・Cookie・APIキー不要、読み取り専用
- 出力はAIがそのまま読めるプレーンテキスト（`--json` も可）
- 有料記事の本文は取得しません（購入者のみ読める部分には触れません）

## 導入はこの1文をAIに貼るだけ

> note-reader を入れて。https://github.com/ellena-na/note-reader の scripts/noteread.py を取得して、status・new・search・user・read の5コマンドを実際に実行して確認して。

手で入れる場合は、Python 3 があればファイルを置くだけです。

```sh
python3 scripts/noteread.py status
```

## コマンド

| コマンド | できること |
|---|---|
| `read <記事URLまたはkey>` | 記事の本文をテキスト化（タイトル・作者・スキ数・公開日つき） |
| `search <キーワード> [--size N]` | キーワード検索 |
| `user <urlname> [--page N]` | クリエイターの記事一覧 |
| `new [--per N]` | 新着記事一覧 |
| `status` | 各経路の疎通確認と所要時間 |

全コマンドに `--json` が付けられます。

```sh
python3 scripts/noteread.py search 登山 --size 5
python3 scripts/noteread.py read https://note.com/<urlname>/n/<key>
python3 scripts/noteread.py user <urlname>
```

## 注意

- note.com の公開エンドポイントを使っています。仕様変更で動かなくなることがあります。その時は `status` でどの経路が落ちたか分かります。
- リクエスト間隔は控えめにしています（最低0.6秒）。大量取得には向きません。
- 取得した本文の著作権は各作者にあります。再配布や商用利用の可否は各自で確認してください。

## ライセンス

MIT

## 注意事項 / Disclaimer

- 本ツールは非公式ツールです。note株式会社とは関係がなく、同社による承認・推奨を受けたものではありません。
- ログイン不要で、公開されている記事のみを読み取ります。アカウント情報・Cookieは一切扱いません。
- 有料記事・メンバーシップ限定記事の本文を取得する機能はありません。技術的な制限を回避する用途には使わないでください。
- 本ツールが利用するエンドポイントは公式APIではありません。仕様変更により予告なく動作しなくなる場合があります。
- 記事の著作権は各クリエイターに帰属します。取得した本文の再配布・転載・販売、およびAI学習用データセットの作成を目的とした一括収集には使わないでください。
- サーバーに負担をかけないよう、短時間に大量のリクエストを送らないでください。エラーが返った場合は間隔を空けてください。
- 利用にあたっては note のご利用規約・コミュニティガイドラインを確認し、自己責任でご利用ください。
- 権利者・note運営から削除・停止の要請があった場合は、速やかに対応します。

Unofficial, read-only tool for public note.com articles. No login, no cookies, no paywall bypass.
Not affiliated with note Inc. Endpoints are unofficial and may break without notice.
Do not use for bulk collection, redistribution, or building AI training datasets. Respect note's Terms.
