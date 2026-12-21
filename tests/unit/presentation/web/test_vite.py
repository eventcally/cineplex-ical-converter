import json

import pytest

from project.presentation.web import vite
from project.presentation.web.vite import vite_entry

MANIFEST = {
    "src/apps/public/main.ts": {
        "file": "assets/public-abc.js",
        "name": "public",
        "isEntry": True,
        "imports": ["_shared-def.js", "_missing.js"],
        "css": ["assets/public-abc.css"],
    },
    "_shared-def.js": {
        "file": "assets/shared-def.js",
        "imports": ["_shared-def.js", "_vendor-ghi.js"],
        "css": ["assets/public-abc.css", "assets/shared-def.css"],
    },
    "_vendor-ghi.js": {"file": "assets/vendor-ghi.js"},
}


@pytest.fixture
def manifest_path(app, tmp_path, monkeypatch):
    path = tmp_path / "manifest.json"
    monkeypatch.setattr(vite, "_manifest_file", lambda: str(path))
    monkeypatch.setattr(vite, "_manifest_cache", {})
    return path


def test_manifest_file_is_inside_the_static_folder(app):
    with app.app_context():
        assert vite._manifest_file().endswith(
            "project/presentation/web/static/dist/.vite/manifest.json"
        )


def test_dev_server(app):
    app.config["VITE_DEV_SERVER_URL"] = "http://localhost:5173/"

    with app.test_request_context():
        tags = vite_entry("public")

    assert tags == (
        '<script type="module" src="http://localhost:5173/static/dist/@vite/client"></script>\n'
        '<script type="module" src="http://localhost:5173/static/dist/src/apps/public/main.ts"></script>'
    )


def test_built_bundle(app, manifest_path):
    manifest_path.write_text(json.dumps(MANIFEST))

    with app.test_request_context():
        tags = vite_entry("public")

    assert tags.split("\n") == [
        '<link rel="stylesheet" href="/static/dist/assets/public-abc.css">',
        '<link rel="stylesheet" href="/static/dist/assets/shared-def.css">',
        '<link rel="modulepreload" href="/static/dist/assets/shared-def.js">',
        '<link rel="modulepreload" href="/static/dist/assets/vendor-ghi.js">',
        '<script type="module" src="/static/dist/assets/public-abc.js"></script>',
    ]


def test_manifest_is_cached_outside_debug(app, manifest_path):
    manifest_path.write_text(json.dumps(MANIFEST))

    with app.test_request_context():
        first = vite_entry("public")
        manifest_path.unlink()
        assert vite_entry("public") == first


def test_manifest_is_reloaded_in_debug(app, manifest_path):
    app.debug = True
    manifest_path.write_text(json.dumps(MANIFEST))

    with app.test_request_context():
        assert "public-abc.js" in vite_entry("public")
        manifest_path.unlink()
        assert vite_entry("public") == "<!-- vite entry 'public' not built -->"


def test_not_built(app, manifest_path):
    with app.test_request_context():
        assert vite_entry("public") == "<!-- vite entry 'public' not built -->"


def test_unknown_entry(app, manifest_path):
    manifest_path.write_text(json.dumps(MANIFEST))

    with app.test_request_context():
        assert vite_entry("<x>") == "<!-- vite entry '&lt;x&gt;' not built -->"
