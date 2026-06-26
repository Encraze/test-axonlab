import app.main as main_mod
from app.config import Settings
from app.main import create_app
from fastapi.testclient import TestClient


def test_spa_served_when_static_dir_set(tmp_path, monkeypatch):
    (tmp_path / "index.html").write_text("<html>spa</html>")
    (tmp_path / "assets").mkdir()
    monkeypatch.setattr(main_mod, "get_settings", lambda: Settings(static_dir=str(tmp_path)))
    app = create_app()
    c = TestClient(app)
    assert c.get("/").text == "<html>spa</html>"
    # unknown non-api path falls back to index.html (client-side routing)
    assert c.get("/review").text == "<html>spa</html>"
    # api still works
    assert c.get("/api/health").status_code == 200
