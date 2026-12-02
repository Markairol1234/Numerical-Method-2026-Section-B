"""Verification of Phase 4 load inputs and independent statics."""
import unittest

import numpy as np

import bridge_core as core
from load_audit import case_resultants
from project_workspace import validated_load_settings


class LoadAuditTests(unittest.TestCase):
    def test_default_resultants_match_full_assembled_load(self):
        model, *_ = core.run_rev3_workflow(False)
        for case in model.load_cases:
            with self.subTest(case=case.id):
                row = case_resultants(model, case)
                for key, value in row.items():
                    if key.startswith("difference_"):
                        self.assertLess(abs(value), 1e-6, key)

    def test_temperature_default_and_reversed_equivalent_load(self):
        positive, *_ = core.run_rev3_workflow(False, temperature_change_C=15)
        negative, *_ = core.run_rev3_workflow(False, temperature_change_C=-15)
        self.assertEqual(positive.load_cases[-1].temperature_loads[0].temperature_change, 15)
        self.assertEqual(negative.load_cases[-1].temperature_loads[0].temperature_change, -15)
        _, original, _ = positive._load_vectors(positive.load_cases[-1])
        _, reversed_load, _ = negative._load_vectors(negative.load_cases[-1])
        self.assertGreater(np.max(np.abs(original)), 0)
        np.testing.assert_array_equal(reversed_load, -original)

    def test_temperature_validation(self):
        self.assertEqual(validated_load_settings({"temperature_change_C": -8.25}),
                         {"temperature_change_C": -8.25})
        for value in (float("nan"), float("inf"), True, "15"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validated_load_settings({"temperature_change_C": value})
