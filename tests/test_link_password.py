"""実行: python -m unittest discover -s tests"""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from mkdocs.exceptions import ConfigurationError
import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("link_password", ROOT / "hooks/link_password.py")
HOOK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HOOK)
PASSWORD = "Validation-only-Travelogue-83!NotARealSecret"


class LinkPasswordTests(unittest.TestCase):
    def test_password_sources_and_empty_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".env").write_text("LINK_PASSWORD='local-${literal}'\n")
            config = SimpleNamespace(config_file_path=str(root / "mkdocs.yml"))
            cases = [
                ({}, "local-${literal}"),
                ({"LINK_PASSWORD": PASSWORD}, PASSWORD),
                ({"CI": "true", "LINK_PASSWORD": PASSWORD}, PASSWORD),
                ({"CI": "true"}, None),
                ({"LINK_PASSWORD": ""}, None),
                ({"LINK_PASSWORD": "   "}, None),
            ]
            for environment, expected in cases:
                with self.subTest(environment=list(environment)), patch.dict(
                    os.environ, environment, clear=True
                ):
                    if expected is None:
                        with self.assertRaises(ConfigurationError):
                            HOOK.on_config(config)
                    else:
                        HOOK.on_config(config)
                        self.assertEqual(HOOK._password, expected)
            (root / ".env").unlink()
            with patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(ConfigurationError):
                    HOOK.on_config(config)

    def test_build_protects_nested_pages_and_search(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            (docs / "Link/nested").mkdir(parents=True)
            (docs / "index.md").write_text("# Home\n\nPublic content marker\n")
            secret = "https://example.com/private-link-marker"
            body = "# Link\n\n## Confidential heading marker\n\n[Private](" + secret + ")\n"
            (docs / "Link/index.md").write_text(body)
            (docs / "Link/nested/page.md").write_text("---\npassword: ''\nlevel: ''\n---\n" + body)
            config = yaml.safe_load((ROOT / "mkdocs.yml").read_text())
            config["hooks"] = [str(ROOT / "hooks/link_password.py")]
            config.pop("extra_css")
            config_path = root / "mkdocs.yml"
            config_path.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False))
            result = subprocess.run(
                [sys.executable, "-m", "mkdocs", "build", "--strict", "-f", str(config_path)],
                env={**os.environ, "CI": "true", "LINK_PASSWORD": PASSWORD},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            site = root / "site"
            for relative in ("Link/index.html", "Link/nested/page/index.html"):
                html = (site / relative).read_text()
                self.assertIn('id="mkdocs-content-password"', html)
                self.assertIn('id="mkdocs-encrypted-content"', html)
            for path in site.rglob("*"):
                if path.suffix in (".html", ".js", ".json"):
                    content = path.read_text()
                    for marker in (secret, "Confidential heading marker", PASSWORD):
                        self.assertNotIn(marker, content, str(path))
            index = json.loads((site / "search/search_index.json").read_text())
            self.assertTrue(index["docs"])
            self.assertFalse(any(item["location"].startswith("Link/") for item in index["docs"]))
            self.assertIn("Public content marker", (site / "index.html").read_text())
            self.assertFalse((root / "encryptcontent.cache").exists())


if __name__ == "__main__":
    unittest.main()
