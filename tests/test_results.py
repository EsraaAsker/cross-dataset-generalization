"""Guards the cross-dataset result tables and the script contracts."""

import ast
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
EXPERIMENTS = {"E1", "E2", "E3", "E4"}


def test_every_script_parses():
    scripts = sorted(SRC.glob("*.py"))
    assert len(scripts) >= 8
    for path in scripts:
        ast.parse(path.read_text(), filename=str(path))


HOME_NEEDLE = "/" + "home/"


def test_scripts_do_not_hardcode_a_home_directory():
    for path in list(SRC.glob("*.py")) + list(SRC.glob("*.sh")):
        text = path.read_text()
        assert HOME_NEEDLE not in text, f"{path.name} hardcodes a home path"


def test_extratrees_summary_covers_the_four_experiments():
    df = pd.read_csv(SRC / "cross_dataset_extratrees_summary.csv", header=[0, 1], index_col=0)
    assert len(df) == 4
    assert set(df.index.str.slice(0, 2)) == EXPERIMENTS, df.index.tolist()
    for metric in ("accuracy", "balanced_accuracy", "macro_f1"):
        assert df[(metric, "mean")].between(0, 1).all()
        assert (df[(metric, "std")] >= 0).all()


def test_every_committed_csv_reads():
    for path in sorted(SRC.glob("*.csv")):
        assert not pd.read_csv(path).empty, path.name


def test_manifests_name_the_datasets():
    manifest = json.dumps(json.loads((SRC / "cross_dataset_manifest.json").read_text())).lower()
    for dataset in ("knee_pad", "phytmo"):
        assert dataset in manifest, dataset
    gaitex = json.dumps(json.loads((SRC / "gaitex_zenodo_record.json").read_text())).lower()
    assert "gaitex" in gaitex
