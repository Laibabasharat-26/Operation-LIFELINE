"""Shared test helpers."""
import os
import unittest

from src.common import loader

DATA_PATHS = ["data/master", "data/cases.xlsx"]
_cache = {}


def data():
    """Load the data once. Prefers data/master (if it holds cases.csv), else data/cases.xlsx."""
    if "d" not in _cache:
        path = None
        if os.path.exists("data/master/cases.csv"):
            path = "data/master"
        elif os.path.exists("data/cases.xlsx"):
            path = "data/cases.xlsx"
        _cache["d"] = loader.load_auto(path) if path else None
    return _cache["d"]


def need_data(test):
    return unittest.skipIf(data() is None, "no data file found")(test)


def case(case_id):
    return loader.get_case(data(), case_id)


def tier_s_ids():
    return loader.list_cases(data(), "S")
