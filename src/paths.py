"""Folder locations, worked out from this file so the scripts run from any directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN = ROOT / "data/simulation_design"
ANNOTATIONS = ROOT / "data/annotations"
RUNS = {"first_run": ROOT / "data/first_run/transcripts", "second_run": ROOT / "data/second_run/transcripts"}
JUDGES = ROOT / "judges"
