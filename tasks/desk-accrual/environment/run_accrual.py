#!/usr/bin/env python3
from pathlib import Path

from accrual import run_from_paths

run_from_paths(Path("/app/data/trades.csv"), Path("/app/results.json"))
