"""Regression tests for DWG-005 annotation layout."""
from dataclasses import replace
from io import BytesIO
import unittest
from xml.etree import ElementTree

from matplotlib.backends.backend_agg import FigureCanvasAgg

import bridge_core as core
from structural_drawings import DrawingModel, DrawingOptions, VIEWS, drawing_figure


def ids(figure):
    return [artist for artist in figure.axes[0].texts if (artist.get_gid() or "").startswith(
        ("representative-id-", "selected-id-", "section-reference-"))]


class DrawingLabelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bridge = DrawingModel("Forth Bridge", "ref", core.NODES, tuple(core.MEMBERS), core.SUPPORTS,
                                  core.MEMBER_GROUPS, tuple(core.VISUAL_CONTEXT), core.MEMBER_SECTION_IDS)

    def test_reference_elevation_spans_the_bridge_and_is_deterministic(self):
        options = DrawingOptions(group_labels=True, nodes=True, context=True)
        first = ids(drawing_figure(self.bridge, "elevation", options))
        reverse = replace(self.bridge, members=tuple(reversed(self.bridge.members)))
        second = ids(drawing_figure(reverse, "elevation", options))
        self.assertEqual([(label.get_gid(), label.xy, label.xyann) for label in first],
                         [(label.get_gid(), label.xy, label.xyann) for label in second])
        self.assertGreaterEqual(len(first), 6)
        self.assertEqual({min(3, int(label.xy[0] / 365)) for label in first}, {0, 1, 2, 3})

    def test_all_sheets_have_clear_text_and_valid_anchors(self):
        for view in VIEWS:
            with self.subTest(view=view):
                figure = drawing_figure(self.bridge, view, DrawingOptions(group_labels=True, nodes=True, context=True))
                canvas = FigureCanvasAgg(figure)
                canvas.draw()
                renderer = canvas.get_renderer()
                ax = figure.axes[0]
                visible = {line.get_gid(): line for line in ax.lines}
                labels = ids(figure)
                self.assertGreaterEqual(len(labels), 4)
                seen = set()
                blocked = [line.get_window_extent(renderer) for gid, line in visible.items()
                           if (gid or "").startswith("support-N")]
                blocked.extend(artist.get_window_extent(renderer) for artist in ax.texts if artist not in labels)
                for label in labels:
                    member = label.get_text()
                    self.assertNotIn(member, seen)
                    seen.add(member)
                    xs, ys = visible[member].get_data()
                    self.assertEqual(tuple(label.xy), ((xs[0]+xs[1])/2, (ys[0]+ys[1])/2))
                    bounds = label.get_bbox_patch().get_window_extent(renderer)
                    self.assertFalse(any(bounds.overlaps(box) for box in blocked), label.get_gid())
                    blocked.append(bounds)

    def test_selected_priority_and_visibility_on_edited_project(self):
        nodes = {1:(10,0,0),2:(20,10,0),3:(45,4,0),4:(70,12,0)}
        members = (("Edit-A",1,2),("Edit-B",3,4),("Edit-C",1,3))
        model = DrawingModel("Edited", "new rev", nodes, members, {1:(1,1,1,0,0,0)},
                             {"Edit-A":"A","Edit-B":"A","Edit-C":"C"})
        settings = DrawingOptions(group_labels=True, selected="Edit-A")
        full = ids(drawing_figure(model, "elevation", settings))
        self.assertEqual(full[0].get_gid(), "selected-id-Edit-A")
        self.assertEqual({label.get_text() for label in full}, {"Edit-A", "Edit-C"})
        filtered = ids(drawing_figure(model, "elevation", replace(settings, group="C")))
        self.assertEqual([label.get_text() for label in filtered], ["Edit-C"])
        for options in (replace(settings, members=False), DrawingOptions(selected="removed"), DrawingOptions()):
            self.assertEqual(ids(drawing_figure(model, "elevation", options)), [])
        with BytesIO() as stream:
            drawing_figure(model, "elevation", settings).savefig(stream, format="svg")
            xml = ElementTree.fromstring(stream.getvalue())
            self.assertIsNotNone(xml.find(".//*[@id='selected-id-Edit-A']"))
            self.assertIsNotNone(xml.find(".//*[@id='representative-id-Edit-C']"))
            self.assertIsNone(xml.find(".//{http://www.w3.org/2000/svg}image"))

    def test_coincident_candidate_anchors_are_suppressed(self):
        groups = {"M1": "A", "M2": "B", "M3": "C"}
        model = DrawingModel("Stacked", "r1", {1:(0,0,-1), 2:(100,10,1)},
                             tuple((member,1,2) for member in groups), {}, groups)
        labels = ids(drawing_figure(model, "elevation", DrawingOptions(group_labels=True, selected="M2")))
        self.assertEqual([label.get_gid() for label in labels], ["selected-id-M2"])
