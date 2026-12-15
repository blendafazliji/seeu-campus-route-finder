"""Shared fixtures + automatic final test log.

Every pytest run writes tests/results/final_test_log.csv and final_test_log.md with one row
per test: area, test, what it checks (the test's docstring), result and time.
"""
import csv
import os
import platform
import sys
from datetime import datetime

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from campus_route_finder import load_campus                    # noqa: E402
from campus_route_finder.data import load_tables               # noqa: E402

LOG_DIR = os.path.join(ROOT, "tests", "results")
AREAS = {"test_data_integrity": "Data integrity", "test_loader": "Data checks (loader)",
         "test_search": "Path-finding", "test_edge_cases": "Edge cases", "test_app": "User interface", "test_features": "User features"}


@pytest.fixture(scope="session")
def campus():
    return load_campus()


@pytest.fixture(scope="session")
def tables():
    return load_tables()


@pytest.fixture(scope="session")
def test_campus():
    return load_campus("edges_test.csv")


_rows = []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" or (rep.when == "setup" and rep.outcome != "passed"):
        doc = (item.function.__doc__ or "").strip().splitlines()
        module = item.module.__name__.split(".")[-1]
        _rows.append({
            "test_id": f"FT{len(_rows) + 1:02d}",
            "area": AREAS.get(module, module),
            "test": item.name,
            "what_it_checks": doc[0] if doc else "",
            "result": {"passed": "PASS", "failed": "FAIL", "skipped": "SKIPPED"}[rep.outcome],
            "seconds": round(rep.duration, 3),
        })


def pytest_sessionfinish(session, exitstatus):
    if not _rows:
        return
    os.makedirs(LOG_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(os.path.join(LOG_DIR, "final_test_log.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(_rows[0]) + ["date"])
        w.writeheader()
        for r in _rows:
            w.writerow({**r, "date": stamp})
    passed = sum(r["result"] == "PASS" for r in _rows)
    lines = [f"# Final test log", "",
             f"Run: {stamp} · Python {platform.python_version()} · {platform.system()}", "",
             f"**{passed} of {len(_rows)} tests passed.**", "",
             "| ID | Area | What it checks | Result |", "|---|---|---|---|"]
    lines += [f"| {r['test_id']} | {r['area']} | {r['what_it_checks']} | {r['result']} |" for r in _rows]
    with open(os.path.join(LOG_DIR, "final_test_log.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
