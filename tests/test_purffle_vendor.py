from pathlib import Path
import py_compile


ROOT = Path(__file__).resolve().parents[1]
VENDORED = ROOT / "vendor" / "purffle_shorts"


def test_purffle_snapshot_has_mit_license_and_provenance():
    assert (VENDORED / "LICENSE").is_file()
    readme = (VENDORED / "README.md").read_text(encoding="utf-8")
    assert "a9a82460ab2f2612f94b15cc9e3badc44b2233e8" in readme
    assert "MIT" in readme


def test_vendored_python_modules_compile():
    package = VENDORED / "purffle_shorts"
    files = sorted(package.rglob("*.py"))
    assert len(files) >= 30
    for source in files:
        py_compile.compile(str(source), doraise=True)
