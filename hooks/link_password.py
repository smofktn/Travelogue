"""Link 配下を保護し、ローカルの .env と CI の環境変数を同じ入口で扱う。"""

import os
from pathlib import Path

from dotenv import dotenv_values
from mkdocs.exceptions import ConfigurationError
from mkdocs.plugins import event_priority

_password = None


@event_priority(100)
def on_config(config):
    global _password
    # 環境変数を優先し、CI ではローカルファイルへのフォールバックをしない。
    local_values = {}
    if not os.environ.get("CI"):
        local_values = dotenv_values(
            Path(config.config_file_path).parent / ".env", interpolate=False
        )
    _password = os.environ.get("LINK_PASSWORD", local_values.get("LINK_PASSWORD"))
    if not isinstance(_password, str) or not _password.strip():
        raise ConfigurationError(
            "LINK_PASSWORD を設定してください。ローカルは .env、"
            "CI は GitHub Actions Secrets を使用します。"
        )
    return config


@event_priority(100)
def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri.startswith("Link/"):
        # 空の password や level が記事にあっても、保護を解除させない。
        page.meta.pop("level", None)
        page.meta["password"] = _password
    return markdown
