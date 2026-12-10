# Copyright© 1986-2024 Altair Engineering Inc.

import unittest
from unittest.mock import patch

from pkr.utils import PkrMerger, merge


class TestMerge(unittest.TestCase):
    """
    TestMerge tests the behavior of the merge function in pkr/utils.py.

    The current test set does not cover all possible behaviors of the merge
    function.
    """

    def test_none_source(self):
        source = None
        dest = {"key": "value"}
        result = merge(source, dest)
        self.assertEqual(result, dest)
        self.assertIsNone(source)

    def test_empty_source(self):
        source = {}
        dest = {"key": "value"}
        result = merge(source, dest)
        self.assertEqual(result, dest)

    def test_type_check(self):
        base = {"key": "value"}
        overload = None
        with self.assertRaises(TypeError):
            merge(base, overload, raise_on_type_mismatch=True)

    def test_empty_overload(self):
        base = {"key": "value"}
        overload = {}
        result = merge(base, overload)
        self.assertEqual(result, base)

        # Mutate result, should not change overload
        result["test"] = 12
        self.assertNotIn("test", overload)

    def test_simple_merge(self):
        base = {"key2": "old value", "key3": 9}
        overload = {"key1": "value", "key2": "new value"}
        result = merge(base, overload)

        # Result should include all unique keys and any duplicates should
        # have the value from source.
        self.assertEqual(
            result,
            {"key1": "value", "key2": "new value", "key3": 9},
        )

    def test_merge_without_overwrite(self):
        base = {"ip_address": "192.0.2.10", "nested": {"value": "explicit"}}
        overload = {
            "ip_address": "192.0.2.20",
            "nested": {"value": "detected", "new": True},
        }

        result = merge(base, overload, overwrite=False)

        self.assertEqual(
            result,
            {
                "ip_address": "192.0.2.10",
                "nested": {"value": "explicit", "new": True},
            },
        )

    def test_type_conflict_without_overwrite(self):
        self.assertEqual(
            merge({"value": "explicit"}, {"value": 42}, overwrite=False),
            {"value": "explicit"},
        )


class TestPkrMerger(unittest.TestCase):
    def test_strategy_switching(self):
        for default_overwrite in (True, False):
            with self.subTest(default_overwrite=default_overwrite):
                merger = PkrMerger(default_overwrite)
                for overwrite in (False, True, False, True):
                    base = {
                        "ip_address": "192.0.2.10",
                        "nested": {"value": "explicit"},
                        "conflict": "explicit",
                        "list": [1],
                        "set": {1},
                    }
                    overload = {
                        "ip_address": "192.0.2.20",
                        "nested": {"value": "detected", "new": True},
                        "conflict": 42,
                        "list": [2],
                        "set": {2},
                    }
                    merger.warnings.clear()

                    result = merger.merge(base, overload, overwrite=overwrite)

                    self.assertEqual(
                        result,
                        {
                            "ip_address": "192.0.2.20" if overwrite else "192.0.2.10",
                            "nested": {
                                "value": "detected" if overwrite else "explicit",
                                "new": True,
                            },
                            "conflict": 42 if overwrite else "explicit",
                            "list": [1, 2],
                            "set": {1, 2},
                        },
                    )
                    self.assertEqual(
                        merger.warnings,
                        (
                            {"conflict": "type mismatch: overriding a str with a int"}
                            if overwrite
                            else {}
                        ),
                    )

    def test_strategy_restored_after_exception(self):
        merger = PkrMerger()
        with patch("pkr.utils.Merger.merge", side_effect=ValueError("merge failed")):
            with self.assertRaisesRegex(ValueError, "merge failed"):
                merger.merge({}, {}, overwrite=False)

        self.assertEqual(
            merger.merge({"value": "old"}, {"value": "new"}),
            {"value": "new"},
        )
