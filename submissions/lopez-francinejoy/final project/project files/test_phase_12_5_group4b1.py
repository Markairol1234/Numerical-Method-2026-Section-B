"""Cover release poster publication and the reproduced OpenGL event faults."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, skipIf
from unittest.mock import Mock, patch

from PyQt6.QtCore import QPoint, QPointF, Qt
from PyQt6.QtWidgets import QMessageBox

from bridge_app import GLBridgeView
import poster_publication as poster


class PosterTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "Unicode 参考"
        self.source = self.root / poster.POSTER
        self.source.parent.mkdir(parents=True)
        self.source.with_suffix(".pdf").write_bytes(b"accepted PDF")
        self.source.with_suffix(".png").write_bytes(b"accepted PNG")
        self.window = Mock()
        self.patches = patch.multiple(poster, ROOT=self.root, QFileDialog=Mock(), QMessageBox=Mock())
        self.patches.start()
        self.addCleanup(self.patches.stop)
        poster.QFileDialog.Option.DontConfirmOverwrite = 1

    def test_open_routes_each_format_and_reports_missing_or_refused(self):
        with patch.object(poster.QDesktopServices, "openUrl", return_value=True) as open_url:
            for suffix in (".pdf", ".png"):
                poster.open_poster(self.window, suffix)
                self.assertEqual(Path(open_url.call_args.args[0].toLocalFile()), self.source.with_suffix(suffix))
            open_url.return_value = False
            poster.open_poster(self.window, ".pdf")
            poster.QMessageBox.warning.assert_called_once()
            self.source.with_suffix(".pdf").unlink()
            poster.open_poster(self.window, ".pdf")
            self.assertEqual(open_url.call_count, 3)
            self.assertEqual(poster.QMessageBox.warning.call_count, 2)

    def test_open_reports_file_access_denial_before_launching_viewer(self):
        with (patch.object(poster.Path, "open", side_effect=PermissionError("access denied")),
              patch.object(poster.QDesktopServices, "openUrl") as open_url):
            poster.open_poster(self.window, ".png")
        open_url.assert_not_called()
        self.assertIn("denied read access", poster.QMessageBox.warning.call_args.args[2])

    def test_copy_formats_confirmation_cancel_and_protection(self):
        outside = self.root.parent
        for selected, suffix in poster.FORMATS.items():
            destination = outside / f"Print 参考{suffix}"
            poster.QFileDialog.getSaveFileName.return_value = (str(destination.with_suffix("")), selected)
            poster.save_poster_as(self.window)
            self.assertEqual(destination.read_bytes(), self.source.with_suffix(suffix).read_bytes())
        poster.QFileDialog.getSaveFileName.return_value = ("", "")
        poster.save_poster_as(self.window)
        self.assertEqual(len(list(outside.iterdir())), 3)
        poster.QMessageBox.StandardButton = QMessageBox.StandardButton
        destination = outside / "existing.pdf"
        destination.write_bytes(b"older")
        poster.QFileDialog.getSaveFileName.return_value = (str(destination), "PDF (*.pdf)")
        for answer, expected in ((QMessageBox.StandardButton.No, b"older"),
                                 (QMessageBox.StandardButton.Yes, b"accepted PDF")):
            poster.QMessageBox.question.return_value = answer
            poster.save_poster_as(self.window)
            self.assertEqual(destination.read_bytes(), expected)
        for invalid in (self.source.with_suffix(".pdf"), outside / "nodes.csv",
                        outside / "Original_Forth_Bridge_A1_Poster.pdf", outside / "missing" / "poster.pdf"):
            poster.QFileDialog.getSaveFileName.return_value = (str(invalid), "PDF (*.pdf)")
            poster.save_poster_as(self.window)
        self.assertEqual(poster.QMessageBox.warning.call_count, 4)
        with patch.object(poster.Path, "replace", side_effect=PermissionError("busy destination")):
            poster.QFileDialog.getSaveFileName.return_value = (str(destination), "PDF (*.pdf)")
            destination.write_bytes(b"protected existing bytes")
            poster.save_poster_as(self.window)
        self.assertEqual(destination.read_bytes(), b"protected existing bytes")


@skipIf(GLBridgeView is None, "Optional OpenGL renderer dependencies are unavailable")
class NavigationTests(TestCase):
    def test_pixel_delta_zooms_and_large_events_are_bounded(self):
        view = SimpleNamespace(zoom=Mock())
        event = SimpleNamespace(angleDelta=lambda: QPoint(), pixelDelta=lambda: QPoint(0, 30), accept=Mock())
        GLBridgeView.wheelEvent(view, event)
        self.assertAlmostEqual(view.zoom.call_args.args[0], 1.15 ** .25)
        event.angleDelta = lambda: QPoint(0, -12000)
        GLBridgeView.wheelEvent(view, event)
        self.assertAlmostEqual(view.zoom.call_args.args[0], 1.15 ** -2)

    def test_release_only_motion_is_camera_drag_without_pick(self):
        button = Qt.MouseButton.LeftButton
        view = SimpleNamespace(_press_pos=QPoint(30, 30), _gesture_button=button, _dragged=False,
                               _zoom_box=Mock(), _move_camera=Mock(), pick_entity=Mock())
        view._zoom_box.isVisible.return_value = False
        event = SimpleNamespace(button=lambda: button, position=lambda: QPointF(70, 50),
                                modifiers=lambda: Qt.KeyboardModifier.NoModifier, accept=Mock())
        GLBridgeView.mouseReleaseEvent(view, event)
        view._move_camera.assert_called_once_with(QPoint(70, 50), Qt.KeyboardModifier.NoModifier)
        view.pick_entity.assert_not_called()
        self.assertIsNone(view._gesture_button)
