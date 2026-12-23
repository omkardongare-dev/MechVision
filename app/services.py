
import os
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import (
    RandomForestRegressor,
    HistGradientBoostingRegressor
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.model_selection import train_test_split

from config import Config


FEATURES = (
    ["setting_1", "setting_2", "setting_3"]
    + [f"sensor_{i}" for i in range(1, 22)]
)


def get_model_path():
    return os.path.join(Config.MODEL_DIR, "best_rul_model.joblib")


def get_metrics_path():
    return os.path.join(Config.MODEL_DIR, "metrics.joblib")


def demo_frame(n_engines=120, cycles=90, seed=7):
    """Synthetic demonstration data, not real NASA benchmark data."""

    rng = np.random.default_rng(seed)
    rows = []

    for engine in range(1, n_engines + 1):
        life = int(rng.integers(55, cycles + 1))
        base = rng.normal(0, 0.15, 21)

        for c in range(1, life + 1):
            degradation = c / life

            settings = [
                rng.normal(0, 0.5),
                rng.normal(0, 0.3),
                rng.normal(100, 2)
            ]

            sensors = []

            for j in range(21):
                trend = degradation * (
                    0.8 if j in [1, 4, 6, 9, 10, 13, 18] else 0.18
                )

                sensors.append(
                    float(
                        100 + base[j] * 10
                        + trend * 20
                        + rng.normal(0, 1.4)
                    )
                )

            rows.append([
                engine, c, *settings, *sensors,
                max(0, life - c)
            ])

    return pd.DataFrame(
        rows,
        columns=["unit", "cycle", *FEATURES, "RUL"]
    )


def load_training_data(path=None):
    if path and os.path.exists(path):
        raw = pd.read_csv(path, sep=r"\s+", header=None)
        raw = raw.dropna(axis=1, how="all")

        if raw.shape[1] < 26:
            raise ValueError(
                "Expected a NASA C-MAPSS training file with 26 columns."
            )

        raw = raw.iloc[:, :26]

        raw.columns = [
            "unit", "cycle",
            "setting_1", "setting_2", "setting_3",
            *[f"sensor_{i}" for i in range(1, 22)]
        ]

        max_cycle = raw.groupby("unit")["cycle"].max()

        raw["RUL"] = (
            raw["unit"].map(max_cycle) - raw["cycle"]
        )

        return raw

    return demo_frame()


def train_models(df):
    """Train resource-efficient models and save the best model."""

    os.makedirs(Config.MODEL_DIR, exist_ok=True)

    X = df[FEATURES].replace(
        [np.inf, -np.inf], np.nan
    )

    X = X.fillna(X.median())

    y = df["RUL"].clip(upper=125)

    if "unit" in df.columns and df["unit"].nunique() >= 5:
        units = df["unit"].unique()

        train_units, test_units = train_test_split(
            units,
            test_size=0.2,
            random_state=42
        )

        train_mask = df["unit"].isin(train_units)
        test_mask = df["unit"].isin(test_units)

        X_train, X_test = X.loc[train_mask], X.loc[test_mask]
        y_train, y_test = y.loc[train_mask], y.loc[test_mask]

    else:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=0.2,
            random_state=42
        )

    candidates = {
        "Random Forest": RandomForestRegressor(
            n_estimators=32,
            max_depth=9,
            min_samples_leaf=3,
            max_features=0.8,
            random_state=42,
            n_jobs=1
        ),

        "Gradient Boosting": HistGradientBoostingRegressor(
            max_iter=50,
            max_leaf_nodes=15,
            learning_rate=0.08,
            random_state=42
        )
    }

    results = []
    best_model = None
    best_mae = float("inf")
    best_name = None

    for name, model in candidates.items():
        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        mae = mean_absolute_error(y_test, predictions)
        rmse = mean_squared_error(y_test, predictions) ** 0.5
        r2 = r2_score(y_test, predictions)

        results.append({
            "model": name,
            "mae": round(float(mae), 3),
            "rmse": round(float(rmse), 3),
            "r2": round(float(r2), 3)
        })

        if mae < best_mae:
            best_model = model
            best_mae = mae
            best_name = name

    joblib.dump(
        {
            "model": best_model,
            "features": FEATURES,
            "name": best_name
        },
        get_model_path()
    )

    joblib.dump(results, get_metrics_path())

    return results


def ensure_demo_model():
    """Create lightweight demo artifacts only when missing."""

    model_path = get_model_path()
    metrics_path = get_metrics_path()

    if os.path.exists(model_path) and os.path.exists(metrics_path):
        return True

    try:
        os.makedirs(Config.MODEL_DIR, exist_ok=True)

        # Smaller dataset for Render's limited memory.
        train_models(
            demo_frame(n_engines=30, cycles=60)
        )

        return True

    except Exception as error:
        print(f"Demo model initialization failed: {error}")
        return False


def predict_rul(values):
    model_path = get_model_path()

    if not os.path.exists(model_path):
        if not ensure_demo_model():
            raise RuntimeError(
                "The prediction model could not be initialized."
            )

    pack = joblib.load(model_path)

    row = pd.DataFrame([values], columns=FEATURES)

    row = row.replace(
        [np.inf, -np.inf], np.nan
    ).fillna(0)

    rul = max(
        0.0,
        float(pack["model"].predict(row)[0])
    )

    health = (
        "Healthy" if rul > 50
        else "Warning" if rul > 20
        else "Critical"
    )

    return rul, health, pack["name"]


def model_metrics():
    if not ensure_demo_model():
        return []

    try:
        return joblib.load(get_metrics_path())
    except Exception as error:
        print(f"Could not load model metrics: {error}")
        return []


def feature_importance():
    if not ensure_demo_model():
        return []

    try:
        pack = joblib.load(get_model_path())
        model = pack["model"]

        importance = getattr(
            model, "feature_importances_", None
        )

        if importance is None:
            return []

        return sorted(
            [
                {
                    "feature": feature,
                    "importance": round(float(value), 4)
                }
                for feature, value in zip(FEATURES, importance)
            ],
            key=lambda item: item["importance"],
            reverse=True
        )[:10]

    except Exception as error:
        print(f"Could not load feature importance: {error}")
        return []
