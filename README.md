# timetree-python

> **⚠️ 非公式ライブラリ**  
> TimeTree が公式に提供している API ではありません。自己責任でご使用ください。  
> TimeTree の利用規約に反する使い方はしないでください。

Python から TimeTree Web API を操作するための非公式クライアントライブラリです。  

---

## 機能

| 機能 | メソッド |
|---|---|
| ログイン | `client.signin(email, password)` |
| 認証情報取得 | `client.get_auth_info()` |
| ユーザー情報取得 | `client.get_user()` |
| ユーザー設定取得 | `client.get_user_setting()` |
| カレンダー一覧取得 | `client.get_calendars()` |
| カレンダーメンバー取得 | `client.get_calendar_users(calendar_id)` |
| カレンダー既読マーク | `client.mark_calendar_read(calendar_id)` |
| イベント全件取得 | `client.get_events_sync(calendar_id)` |
| イベント差分取得 | `client.get_events(calendar_id, since=None)` |
| イベント作成 | `client.create_event(calendar_id, title, start_at, end_at, ...)` |
| イベント削除 | `client.delete_event(calendar_id, event_id)` |
| イベントアクティビティ取得 | `client.get_event_activities(calendar_id, event_id)` |
| 祝日取得 | `client.get_memorial_days(from_date, to_date)` |

---

## インストール

```bash
git clone https://github.com/Tiv122530/timetree.git
cd timetree/timetree-python
pip install -r requirements.txt
```

---

## クイックスタート

### 認証情報の設定

認証情報は**環境変数**で渡してください。ソースコードに直接書かないでください。

```bash
# Linux / macOS
export TIMETREE_EMAIL="you@example.com"
export TIMETREE_PASSWORD="yourpassword"

# Windows (PowerShell)
$env:TIMETREE_EMAIL = "you@example.com"
$env:TIMETREE_PASSWORD = "yourpassword"
```

---

### ログインとユーザー情報の取得

```python
from timetree import TimeTreeClient

client = TimeTreeClient()
client.signin("you@example.com", "yourpassword")

user = client.get_user()
print(user.name, user.id)

setting = client.get_user_setting()
print(setting.lang)
```

---

### カレンダーの取得

```python
from timetree import TimeTreeClient

client = TimeTreeClient()
client.signin("you@example.com", "yourpassword")

calendars = client.get_calendars()
for cal in calendars:
    print(cal.id, cal.name)
    members = client.get_calendar_users(cal.id)
    for m in members:
        print("  ->", m.name, m.user_id)
```

---

### イベントの作成と削除

```python
from datetime import datetime, timezone
from timetree import TimeTreeClient

client = TimeTreeClient()
client.signin("you@example.com", "yourpassword")

calendars = client.get_calendars()
cal = calendars[0]

start = datetime(2026, 5, 1, 10, 0, 0, tzinfo=timezone.utc)
end   = datetime(2026, 5, 1, 11, 0, 0, tzinfo=timezone.utc)

event = client.create_event(
    calendar_id=cal.id,
    title="Python で作成したイベント",
    start_at=start,
    end_at=end,
    note="timetree-python から作成",
    location="東京",
)
print(event.id, event.title)

# 削除
client.delete_event(cal.id, event.id)
```

---

### イベントの差分取得

```python
# 初回: 全件取得
events, since = client.get_events(calendar_id)

# 次回以降: since を保存しておき、差分のみ取得
new_events, since = client.get_events(calendar_id, since=since)
```

---

### 祝日の取得

```python
from datetime import datetime
from timetree import TimeTreeClient

client = TimeTreeClient()
client.signin("you@example.com", "yourpassword")

holidays = client.get_memorial_days(
    from_date=datetime(2026, 1, 1),
    to_date=datetime(2026, 12, 31),
    countries=["JP"],
)
for h in holidays:
    print(h.date, h.name)
```

---

## サンプルスクリプトの実行

```bash
python timetree-python/examples/signin.py
python timetree-python/examples/get_calendars.py
python timetree-python/examples/create_event.py
```

---

## API リファレンス

### `TimeTreeClient`

#### `signin(email, password) -> dict`

TimeTree にログインします。セッション Cookie と CSRF トークンが自動的に保持されます。

#### `get_auth_info() -> dict`

登録済み認証手段（メール / Facebook / Apple）の情報を返します。

#### `get_user() -> User`

| フィールド | 型 | 説明 |
|---|---|---|
| `id` | `int` | ユーザー ID |
| `uuid` | `str` | UUID |
| `name` | `str` | 表示名 |
| `gender` | `str \| None` | 性別 |
| `birthday` | `datetime \| None` | 誕生日 |

#### `get_calendars() -> list[Calendar]`

| フィールド | 型 | 説明 |
|---|---|---|
| `id` | `int` | カレンダー ID |
| `name` | `str` | カレンダー名 |
| `alias_code` | `str` | 招待コード |
| `purpose` | `str \| None` | 用途 |

#### `create_event(calendar_id, title, start_at, end_at, *, all_day, label_id, note, location, attendees, start_timezone, end_timezone) -> Event`

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `calendar_id` | `int` | 必須 | カレンダー ID |
| `title` | `str` | 必須 | タイトル |
| `start_at` | `datetime` | 必須 | 開始日時 |
| `end_at` | `datetime` | 必須 | 終了日時 |
| `all_day` | `bool` | `False` | 終日イベント |
| `label_id` | `int` | `1` | カラーラベル (1–10) |
| `note` | `str` | `""` | メモ |
| `location` | `str` | `""` | 場所 |
| `attendees` | `list[int]` | `[]` | 参加者ユーザー ID |
| `start_timezone` | `str` | `"Asia/Tokyo"` | 開始タイムゾーン |
| `end_timezone` | `str` | `"Asia/Tokyo"` | 終了タイムゾーン |

---

## 例外

| クラス | 発生条件 |
|---|---|
| `TimeTreeError` | その他のエラー (基底クラス) |
| `AuthError` | 認証失敗 (400 / 401 / 403) |
| `NotFoundError` | リソースが存在しない (404) |
| `RateLimitError` | レート制限 (429) |

---

## セキュリティに関する注意事項

- **HAR ファイルをリポジトリにコミットしないでください。** セッショントークンやパスワードが含まれます。
- 認証情報はソースコードに直接書かず、環境変数 (`.env` など) で管理してください。
- `.gitignore` に `.env` と `*.har` が登録されています。

---

## ライセンス

MIT
