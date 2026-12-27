"""Local training entry point. No device or network access required."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.datasets import build_datasets
from ml.exporter import export_model_artifacts
from ml.training.solver import fit


def train_and_export():
    train, validation = build_datasets(ROOT / "data/device", ROOT / "data/raw", ROOT / "data/processed")
    features, bias = fit(train, validation)
    return export_model_artifacts(
        features, bias, ROOT / "ml/model_weights.json",
        ROOT / "android/app/src/main/java/com/zerobuzz/ml/SemanticModelWeights.kt",
    )


if __name__ == "__main__":
    train_and_export()
