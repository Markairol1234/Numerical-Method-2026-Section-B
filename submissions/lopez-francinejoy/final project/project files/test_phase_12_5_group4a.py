"""Check that interrupted publication only rolls back its own outputs."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from result_publication import publish_result_files


class PublicationFailureTests(TestCase):
    def test_second_final_open_failure_removes_first_preserves_racing_file(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            first, second = (folder / "r.csv", folder / "r.stations.csv")
            create = lambda path: path.write_text("new")
            real_open = Path.open

            def open_with_conflict(path, mode="r", *args, **kwargs):
                if path == second and mode == "xb":
                    with real_open(path, "w", encoding="utf-8") as stream:
                        stream.write("existing")
                return real_open(path, mode, *args, **kwargs)

            with patch.object(Path, "open", open_with_conflict), self.assertRaises(FileExistsError):
                publish_result_files({first: create, second: create}, ensure_current=lambda: True)
            self.assertFalse(first.exists())
            self.assertEqual(second.read_text(), "existing")
            self.assertEqual(list(folder.iterdir()), [second])
