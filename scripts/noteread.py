#!/usr/bin/env python3
"""note-reader — AIエージェント向け note.com リーダー

ログイン不要・Cookie不要・APIキー不要・標準ライブラリのみ・読み取り専用。
note.com の公開エンドポイントだけを使う。有料記事の本文は取得しない。

使い方:
  noteread.py read <記事URLまたはkey> [--json]
  noteread.py search <キーワード> [--size N] [--json]
  noteread.py user <urlname> [--page N] [--json]
  noteread.py new [--per N] [--json]
  noteread.py status [--json]
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://note.com"
UA = "note-reader/0.1 (read-only; +https://note.com)"
MIN_INTERVAL = 0.6  # 秒。連続リクエスト時の最低間隔
_last_request = 0.0


def fetch(path):
    """公開エンドポイントを1回だけ叩く。失敗したら例外をそのまま上げる。"""
    global _last_request
    wait = MIN_INTERVAL - (time.time() - _last_request)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    _last_request = time.time()
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.loads(res.read().decode("utf-8"))


def html_to_text(body):
    if not body:
        return ""
    text = re.sub(r"(?i)<br\s*/?>", "\n", body)
    text = re.sub(r"(?i)</(p|div|h[1-6]|li|blockquote)>", "\n\n", text)
    text = re.sub(r"(?i)<li[^>]*>", "- ", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def note_url(note):
    user = note.get("user") or {}
    urlname = user.get("urlname") or ""
    key = note.get("key") or ""
    return f"{BASE}/{urlname}/n/{key}" if urlname else f"{BASE}/n/{key}"


def summarize(note):
    user = note.get("user") or {}
    return {
        "title": note.get("name") or "",
        "author": user.get("nickname") or user.get("name") or "",
        "urlname": user.get("urlname") or "",
        "key": note.get("key") or "",
        "url": note_url(note),
        "price": note.get("price") or 0,
        "like_count": note.get("like_count", note.get("likeCount")),
        "publish_at": note.get("publish_at") or note.get("publishAt") or "",
    }


def print_list(items):
    for i, it in enumerate(items, 1):
        price = f" 有料{it['price']}円" if it["price"] else ""
        likes = f" スキ{it['like_count']}" if it["like_count"] is not None else ""
        print(f"{i}. {it['title']}")
        print(f"   {it['author']} (@{it['urlname']}) {it['publish_at'][:10]}{likes}{price}")
        print(f"   {it['url']}")


def cmd_read(args):
    m = re.search(r"/n/([A-Za-z0-9]+)", args.target)
    key = m.group(1) if m else args.target.strip()
    data = fetch(f"/api/v3/notes/{urllib.parse.quote(key)}").get("data") or {}
    info = summarize(data)
    paid = bool(info["price"]) and not data.get("can_read")
    body = "" if paid else html_to_text(data.get("body"))
    if args.json:
        print(json.dumps({**info, "paid_locked": paid, "body": body},
                         ensure_ascii=False, indent=2))
        return
    print(info["title"])
    print(f"{info['author']} (@{info['urlname']}) {info['publish_at'][:10]}"
          f" スキ{info['like_count'] if info['like_count'] is not None else '-'}")
    print(info["url"])
    print()
    if paid:
        print(f"[有料記事 {info['price']}円: 本文は購入者のみ読めるため取得していません]")
    else:
        print(body)


def cmd_search(args):
    q = urllib.parse.quote(args.keyword)
    data = fetch(f"/api/v3/searches?context=note&q={q}&size={args.size}&start=0")
    contents = ((data.get("data") or {}).get("notes") or {}).get("contents") or []
    items = [summarize(n) for n in contents]
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
    else:
        print(f"「{args.keyword}」の検索結果 {len(items)}件")
        print_list(items)


def cmd_user(args):
    urlname = urllib.parse.quote(args.urlname.lstrip("@"))
    profile = fetch(f"/api/v2/creators/{urlname}").get("data") or {}
    data = fetch(f"/api/v2/creators/{urlname}/contents?kind=note&page={args.page}")
    contents = (data.get("data") or {}).get("contents") or []
    items = []
    for n in contents:
        it = summarize(n)
        it["author"] = profile.get("nickname") or it["author"]
        it["urlname"] = profile.get("urlname") or it["urlname"]
        it["url"] = note_url({**n, "user": {"urlname": it["urlname"]}})
        items.append(it)
    if args.json:
        print(json.dumps({"profile": {
            "nickname": profile.get("nickname"), "urlname": profile.get("urlname"),
            "note_count": profile.get("noteCount"),
            "follower_count": profile.get("followerCount"),
        }, "notes": items}, ensure_ascii=False, indent=2))
    else:
        print(f"{profile.get('nickname')} (@{profile.get('urlname')})"
              f" 記事{profile.get('noteCount')}件 フォロワー{profile.get('followerCount')}人")
        print_list(items)


def cmd_new(args):
    data = fetch(f"/api/v3/notes?page=1&per={args.per}")
    items = [summarize(n) for n in (data.get("data") or [])]
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
    else:
        print(f"新着記事 {len(items)}件")
        print_list(items)


def cmd_status(args):
    checks = [
        ("new   (新着一覧)", "/api/v3/notes?page=1&per=1"),
        ("search(検索)", "/api/v3/searches?context=note&q=note&size=1&start=0"),
        ("user  (クリエイター)", "/api/v2/creators/note_official"),
    ]
    results = []
    for label, path in checks:
        start = time.time()
        try:
            fetch(path)
            results.append({"route": label, "ok": True,
                            "seconds": round(time.time() - start, 2)})
        except Exception as e:  # 疎通確認なので失敗も結果として出す
            results.append({"route": label, "ok": False,
                            "seconds": round(time.time() - start, 2),
                            "error": str(e)})
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            mark = "OK " if r["ok"] else "NG "
            print(f"{mark} {r['route']}  {r['seconds']}秒"
                  + ("" if r["ok"] else f"  {r['error']}"))


def main():
    parser = argparse.ArgumentParser(prog="noteread", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("read", help="記事を読む")
    p.add_argument("target", help="記事URLまたはkey (例: n0123abcd)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_read)

    p = sub.add_parser("search", help="キーワード検索")
    p.add_argument("keyword")
    p.add_argument("--size", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

    p = sub.add_parser("user", help="クリエイターの記事一覧")
    p.add_argument("urlname", help="noteのID (URLの note.com/<ここ>)")
    p.add_argument("--page", type=int, default=1)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_user)

    p = sub.add_parser("new", help="新着記事一覧")
    p.add_argument("--per", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("status", help="各経路の疎通確認")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_status)

    args = parser.parse_args()
    try:
        args.func(args)
    except urllib.error.HTTPError as e:
        print(f"エラー: HTTP {e.code} ({e.reason})", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"エラー: 接続できません ({e.reason})", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
