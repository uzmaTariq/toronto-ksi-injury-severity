import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder


NUMERICAL_FEATURES = [
    "longitude",
    "latitude",
    "invage",
    "month",
    "day_of_week",
    "hour",
]

CATEGORICAL_FEATURES = [
    "accloc",
    "traffictl",
    "impactype",
    "visible",
    "light",
    "rdsfcond",
    "road_class",
    "vehtype",
    "initdir",
    "pedact",
    "pedcond",
    "manoeuvre",
    "pedtype",
    "cyclistype",
    "cycact",
    "cyccond",
    "road_user",
    "wardname",
    "division",
    "neighbourhood",
]

BOOLEAN_FEATURES = [
    "cyclist",
    "motorcyclist",
    "older_adult",
    "pedestrian",
    "school_child",
    "heavy_truck",
]


def handle_structural_missingness(X):
    X = X.copy()

    pedestrian_features = ["pedact", "pedcond", "pedtype"]
    cyclist_features = ["cyclistype", "cycact", "cyccond"]

    for feature in pedestrian_features:
        mask = X["road_user"].ne("pedestrian") & X[feature].isna()
        X.loc[mask, feature] = "Not Applicable"

    for feature in cyclist_features:
        mask = X["road_user"].ne("cyclist") & X[feature].isna()
        X.loc[mask, feature] = "Not Applicable"

    for feature in ["vehtype", "manoeuvre"]:
        mask = (
            X["road_user"].isin(["passenger", "pedestrian"])
            & X[feature].isna()
        )
        X.loc[mask, feature] = "Not Applicable"

    mask = (
        X["road_user"].eq("passenger")
        & X["initdir"].isna()
    )
    X.loc[mask, "initdir"] = "Not Applicable"

    features_to_fill = (
        pedestrian_features
        + cyclist_features
        + ["vehtype", "manoeuvre", "initdir"]
    )

    for feature in features_to_fill:
        X[feature] = X[feature].fillna("Missing")

    return X


def prepare_primary_features(X):
    X = X.copy()

    X = handle_structural_missingness(X)

    X["accloc"] = X["accloc"].fillna("Not Recorded")

    invalid_age = (
        X["road_user"].isin(["driver", "cyclist", "motorcyclist"])
        & X["invage"].eq(0)
    )

    X.loc[invalid_age, "invage"] = np.nan

    return X


def convert_boolean_features(X):
    return X.astype(int)


def build_primary_preprocessing_pipeline():
    numerical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            (
                "imputer",
                SimpleImputer(
                    strategy="constant",
                    fill_value="Missing",
                ),
            ),
            (
                "encoder",
                OneHotEncoder(handle_unknown="ignore"),
            ),
        ]
    )

    boolean_transformer = FunctionTransformer(
        convert_boolean_features,
        validate=False,
        feature_names_out="one-to-one",
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numerical_transformer, NUMERICAL_FEATURES),
            ("cat", categorical_transformer, CATEGORICAL_FEATURES),
            ("bool", boolean_transformer, BOOLEAN_FEATURES),
        ]
    )

    return Pipeline(
        steps=[
            (
                "prepare_features",
                FunctionTransformer(
                    prepare_primary_features,
                    validate=False,
                ),
            ),
            ("preprocessor", preprocessor),
        ]
    )