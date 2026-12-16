# 本リポジトリについて
* 旅の記録を残す
  * 訪れた場所を地図上でプロット（歩いた街（道）に線を引く）
  * 1旅1頁
    * 金額，タイムスケジュール，やりのこしたこと次回気を付けること，所感を記載

# 環境構築手順メモ
```shell
sudo apt update
```

```shell
sudo apt install build-essential libbz2-dev libdb-dev \
  libreadline-dev libffi-dev libgdbm-dev liblzma-dev \
  libncursesw5-dev libsqlite3-dev libssl-dev \
  zlib1g-dev uuid-dev tk-dev
```

```shell
python3 --version
# Python 3.11.x
```

```shell
sudo apt install python3.11-venv -y
```

```shell
python3 -m venv venv
# 実行場所配下に /venv が生成される
```

```shell
source venv/bin/activate
```

```shell
pip install --upgrade pip  
```

```shell
pip install -r requirements.txt
```

初回は `.env.example` を `.env` にコピーし、`LINK_PASSWORD` にリンク集用のパスワードを設定します。
すでに `.env` がある場合は、そのファイルを編集してください。

```dotenv
LINK_PASSWORD='ここに十分に長いパスワードを設定'
```

```shell
mkdocs serve
# http://127.0.0.1:8000/ でローカル確認
```

# パスワード付きリンク集

`Link` タブのリンク集は `docs/Link/index.md` で編集します。
`docs/Link/` 配下の Markdown は、追加したページも含めて自動で暗号化します。
ページを開くたびにパスワードを入力すると、掲載しているリンクを表示できます。

リンク集には通常の Markdown でリンクを書けます。

```markdown
- [リンクの名前](https://example.com/)
```

旅行記など `docs/Travel/` 内の Markdown からは、リンク集を次のように参照できます。

```markdown
[関連リンク](../Link/index.md#travel)
```

ローカルではリポジトリ直下の `.env` を自動で読み込みます。
`LINK_PASSWORD` 環境変数がある場合はそちらを優先します。
`.env` は Git 管理対象外です。設定変更後は `mkdocs serve` を再起動してください。

GitHub では Settings → Secrets and variables → Actions → New repository secret から
`LINK_PASSWORD` を登録してください。workflow がビルド時の環境変数に渡すため、CI に `.env` は不要です。
パスワードが未設定・空・空白だけの場合は、ローカル・CI ともビルドを中止します。

暗号化には [mkdocs-encryptcontent-plugin](https://github.com/unverbuggt/mkdocs-encryptcontent-plugin) を使用しています。
本文と目次を暗号化し、保護ページをサイト内検索から除外します。ページタイトルと URL は公開されるため、秘密の情報は含めないでください。
保護するのはリンクを掲載したページです。リンク先のサイトや、画像・添付ファイル自体にはパスワードをかけません。
リポジトリが公開されていれば元の Markdown は閲覧できます。
パスワード変更時は再ビルド・再デプロイが必要です。過去に取得されたページは当時のパスワードで開けます。

ビルド確認:

```shell
mkdocs build
```

パスワードの読み込み、配下ページの自動保護、検索・HTML への漏れを確認するテスト:

```shell
python -m unittest discover -s tests
```
