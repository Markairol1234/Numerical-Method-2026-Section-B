"""Independent recovery checks for the supported academic frame model."""
import unittest

import numpy as np

from bridge_results import compute_station_envelopes, station_forces_for_member


class TestPhase5Recovery(unittest.TestCase):
    def test_pure_torque_and_signed_envelope(self):
        ends = np.zeros(12)
        ends[3], ends[9] = -12, 12
        positive = station_forces_for_member("M1", ends, 4, np.zeros(3), [])
        negative = station_forces_for_member("M1", -ends, 4, np.zeros(3), [])
        np.testing.assert_array_equal(positive["torsion_kNm"], np.full(21, 12.0))
        envelope = compute_station_envelopes({9: {"M1": positive}, 4: {"M1": negative}})
        self.assertEqual(envelope["M1"]["torsion_kNm"],
                         {"max": (12.0, 9, 0.0), "min": (-12.0, 4, 0.0)})

    def test_exact_udl_moment_extremum_between_samples(self):
        ends = np.zeros(12)
        ends[1] = 10.0
        profile = station_forces_for_member("M1", ends, 4, np.array([0, -5, 0]), [],
                                            n_stations=4, critical=True)
        idx = np.argmax(profile["moment_z_kNm"])
        self.assertEqual(profile["stations_m"][idx], 2)
        self.assertEqual(profile["moment_z_kNm"][idx], 10)


    def test_cantilever_tip_force_shape_and_endpoints(self):
        from bridge_results import interpolate_member_translation

        length, load, rigidity = 4., 6., 20.
        local_dofs = np.zeros(12)
        local_dofs[7] = load * length**3 / (3 * rigidity)
        local_dofs[11] = load * length**2 / (2 * rigidity)
        x = np.array([0., 1., 2., 4.])
        rotation = np.array([[0,1,0],[-1,0,0],[0,0,1]])
        recovered = interpolate_member_translation(local_dofs, length, x, rotation)
        analytical = load*x**2*(3*length-x)/(6*rigidity)
        np.testing.assert_allclose(recovered["local_translation_m"][:,1], analytical)
        np.testing.assert_allclose(recovered["global_translation_m"][:,0], -analytical)
        np.testing.assert_allclose(recovered["local_chord_relative_m"][[0,-1]], 0)


    def test_coincident_point_loads_have_exact_jump_and_continuous_moment(self):
        ends = np.zeros(12)
        ends[1] = 5
        profile = station_forces_for_member(
            "M1", ends, 4, np.array([0., -2., 0.]),
            [(2., np.array([3., -4., 7.])), (2., np.array([-1., -6., 1.]))],
            critical=True, exact_sides=True,
        )
        i, j = np.flatnonzero(profile["stations_m"] == 2.)
        self.assertEqual(tuple(profile["station_side"][[i, j]]), ("left", "right"))
        for key, expected in (("axial_kN", -2), ("shear_y_kN", 10), ("shear_z_kN", -8),
                              ("moment_y_kNm", 0), ("moment_z_kNm", 0), ("torsion_kNm", 0)):
            self.assertEqual(profile[key][j] - profile[key][i], expected)

    def test_simply_supported_uniform_load_corrects_cubic_field(self):
        from bridge_results import interpolate_member_translation

        length, load, rigidity = 4., -3., 50.
        u = np.zeros(12)
        u[5] = load * length**3 / (24 * rigidity)
        u[11] = -u[5]
        x = np.linspace(0, length, 9)
        corrected = interpolate_member_translation(
            u, length, x, np.eye(3), rigidities=(100., rigidity, 75.),
            uniform=[0., load, 0.],
        )
        expected = load * x * (length**3 - 2 * length * x**2 + x**3) / (24 * rigidity)
        np.testing.assert_allclose(corrected["local_translation_m"][:, 1], expected, atol=1e-15)

    def test_fixed_end_midspan_point_load_deflection(self):
        from bridge_results import interpolate_member_translation

        corrected = interpolate_member_translation(
            np.zeros(12), 4., np.array([0., 2., 4.]), np.eye(3),
            rigidities=(100., 80., 50.), points=[(2., [0., -6., 0.])],
        )
        self.assertAlmostEqual(corrected["local_translation_m"][1, 1], -6 * 4**3 / (192 * 80))
        np.testing.assert_array_equal(corrected["local_translation_m"][[0, -1]], 0)


    def test_envelope_preserves_simultaneous_state_and_station_side(self):
        from bridge_results import signed_state_envelopes

        a = {"N": [-8., -2.], "T": [5., 17.], "stations_m": [2., 2.],
             "station_side": ["left", "right"]}
        b = {"N": [6.], "T": [-30.], "stations_m": [1.],
             "station_side": [""]}
        result = signed_state_envelopes(
            {("case", 1): {"M1": a}, ("combination", 1): {"M1": b}}, ("N", "T")
        )
        self.assertEqual(result["M1"]["N"]["absolute"],
                         {"value": -8., "scenario": ("case", 1), "station_m": 2.,
                          "side": "left", "state": {"N": -8., "T": 5.}})
        self.assertEqual(result["M1"]["T"]["absolute"]["state"], {"N": 6., "T": -30.})


    def test_nodal_envelope_uses_compatible_resultant_and_support_moment(self):
        from types import SimpleNamespace as NS
        from bridge_results import nodal_and_support_envelopes

        model = NS(dof_map={(1, name): i for i, name in
                            enumerate(("DX", "DY", "DZ", "RX", "RY", "RZ"))})
        cases = {1: NS(displacements=np.array([3., 4., 0., 0., 0., .1]),
                       reactions={1: np.array([1., 2., 3.])},
                       reaction_moments={1: np.array([4., 5., 6.])})}
        u, r = nodal_and_support_envelopes(model, cases, [NS(id=1, factors={1: -2.})], [1])
        self.assertEqual(u[1]["translation_m"]["max"]["value"], 10.)
        self.assertEqual(u[1]["translation_m"]["max"]["state"]["UX_m"], -6.)
        self.assertEqual(r[1]["MZ_kNm"]["min"]["value"], -12.)
        self.assertEqual(r[1]["MZ_kNm"]["min"]["scenario"], ("combination", 1))


    def test_stationwise_envelopes_compare_same_coordinate_and_side(self):
        from bridge_results import stationwise_force_envelope
        a = (("case", 1), ("M1", np.zeros(12), 4., np.zeros(3),
                          [(1.25, [0., -5., 0.])]))
        b = (("case", 2), ("M1", np.zeros(12), 4., np.zeros(3),
                          [(2.75, [0., -9., 0.])]))
        result = stationwise_force_envelope(dict((a, b)))
        self.assertEqual(result[1.25, "left"]["shear_y_kN"]["max"]["value"], 0.)
        self.assertEqual(result[1.25, "right"]["shear_y_kN"]["max"]["value"], 5.)
        self.assertEqual(result[2.75, "right"]["shear_y_kN"]["max"]["value"], 9.)
        self.assertEqual(result[2.75, "left"]["shear_y_kN"]["max"]["value"], 5.)


    def test_sampled_uniform_deflection_converges_to_closed_form_peak(self):
        from bridge_results import interpolate_member_translation

        length, q, ei = 4., -3., 50.
        u = np.zeros(12)
        u[5] = q * length**3 / (24 * ei)
        u[11] = -u[5]
        exact = 5 * abs(q) * length**4 / (384 * ei)
        errors = []
        for n in (6, 12, 24, 48):
            x = np.linspace(0, length, n)
            result = interpolate_member_translation(
                u, length, x, np.eye(3), rigidities=(100., ei, 75.), uniform=[0., q, 0.]
            )
            np.testing.assert_array_equal(result["local_chord_relative_m"][[0, -1]], 0)
            self.assertLessEqual(np.max(result["translation_magnitude_m"]), exact)
            errors.append(exact - np.max(result["translation_magnitude_m"]))
        self.assertTrue(all(a > b for a, b in zip(errors, errors[1:])))
        self.assertLess(errors[-1], exact * 0.001)


    def test_streamed_station_csv_retains_exact_governing_side_and_state(self):
        import csv
        import json
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from result_envelope_dialog import write_stationwise_results

        identity = ("case", 4)
        cases = {identity: ("M1", np.zeros(12), 4., np.zeros(3),
                            [(2., np.array([0., -7., 0.]))])}
        with TemporaryDirectory() as temp:
            path = Path(temp) / "result.csv"
            write_stationwise_results(path, {"M1": cases}, {identity: ("C4", "Basic", {4: 1})},
                                      {"analysis_revision": "fixture"}, "Basic cases", lambda _: None)
            with path.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 396)
        row, = [r for r in rows if r["Component (units)"] == "shear_y_kN"
                and r["Extremum"] == "max" and r["Station (m)"] == "2.0"
                and r["Side"] == "right"]
        self.assertEqual(row["Entity"], "M1")
        self.assertEqual(float(row["Signed value"]), 7.)
        self.assertEqual(float(row["Fraction"]), .5)
        self.assertEqual(row["analysis_revision"], "fixture")
        self.assertEqual(json.loads(row["Compatible values"])["moment_z_kNm"], 0.)
