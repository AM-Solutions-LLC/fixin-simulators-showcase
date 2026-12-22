# Excerpt from the fixin simulator's private source, shown for illustration. Trimmed in places.
# © 2026 AM Solutions, LLC. All rights reserved; see LICENSE in the repository root.

UNIX_ONLY = {"termios", "fcntl", "tty", "pty", "grp", "pwd", "resource"}
PACKAGE = Path(__file__).resolve().parent.parent / "obdsim"


class WindowsTest(unittest.TestCase):
    """What can be checked about Windows from here: nothing Unix-only is
    imported when a module loads (only inside the Mac/Linux code paths)."""

    def test_no_unix_only_import_at_module_level(self):
        for path in PACKAGE.glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:  # module level only
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module.split(".")[0]]
                bad = UNIX_ONLY.intersection(names)
