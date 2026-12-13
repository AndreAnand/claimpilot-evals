from pathlib import Path

from claimpilot_evals import promptfoo_tests


def test_root_found_from_working_dir_when_installed(tmp_path, monkeypatch):
    (tmp_path / "claimpilot-evals" / "reports").mkdir(parents=True)
    monkeypatch.delenv("CLAIMPILOT_EVALS_ROOT", raising=False)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(promptfoo_tests, "__file__", "/usr/local/lib/python3.12/site-packages/claimpilot_evals/x.py")
    assert promptfoo_tests._root() == tmp_path / "claimpilot-evals"


def test_env_override(tmp_path, monkeypatch):
    (tmp_path / "reports").mkdir()
    monkeypatch.setenv("CLAIMPILOT_EVALS_ROOT", str(tmp_path))
    assert promptfoo_tests._root() == Path(tmp_path)
