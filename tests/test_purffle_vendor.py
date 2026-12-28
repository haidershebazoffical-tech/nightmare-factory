from pathlib import Path
import py_compile
import unittest


ROOT = Path(__file__).resolve().parents[1]
VENDORED = ROOT / "vendor" / "purffle_shorts"


class PurffleVendorTests(unittest.TestCase):
    def test_snapshot_has_mit_license_and_provenance(self):
        self.assertTrue((VENDORED / "LICENSE").is_file())
        readme = (VENDORED / "README.md").read_text(encoding="utf-8")
        self.assertIn("a9a82460ab2f2612f94b15cc9e3badc44b2233e8", readme)
        self.assertIn("MIT", readme)

    def test_vendored_python_modules_compile(self):
        package = VENDORED / "purffle_shorts"
        files = sorted(package.rglob("*.py"))
        self.assertGreaterEqual(len(files), 30)
        for source in files:
            with self.subTest(source=source.relative_to(ROOT)):
                py_compile.compile(str(source), doraise=True)


if __name__ == "__main__":
    unittest.main()
