import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline

from src.features import build_primary_preprocessing_pipeline


def train_frozen():
    project_root = Path(__file__).resolve().parents[1]
    config_path = project_root / "docs" / "frozen_config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))

    development = pd.read_csv(
        project_root / config["development_file"],
        dtype={"collision_id": "string"},
    )

    first_year, last_year = config["development_years"]
    if set(development["year"]) != set(range(first_year, last_year + 1)):
        raise ValueError("The development CSV has unexpected years.")

    if len(development) != config["development_rows"]:
        raise ValueError("The development row count differs from the frozen config.")

    if development["collision_id"].nunique() != config["development_collisions"]:
        raise ValueError("The collision count differs from the frozen config.")

    if config["model_class"] != "GradientBoostingClassifier":
        raise ValueError("The frozen config must specify GradientBoostingClassifier.")

    predictors = config["predictors"]
    target = development[config["target"]]
    pipeline = Pipeline([
        ("preprocessing", build_primary_preprocessing_pipeline()),
        ("model", GradientBoostingClassifier(**config["model_params"])),
    ])
    pipeline.fit(development[predictors], target)

    return pipeline, config


if __name__ == "__main__":
    pipeline, config = train_frozen()
    print(f"Rebuilt {config['model_class']}")
    print(f"Development records: {config['development_rows']:,}")
    print(f"Predictors: {len(config['predictors'])}")
    print(f"Operating threshold: {config['threshold']!r}")