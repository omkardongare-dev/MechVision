import os, joblib, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, IsolationForest, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score, precision_score, recall_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from config import Config

FEATURES = ["setting_1","setting_2","setting_3"] + [f"sensor_{i}" for i in range(1,22)]

def demo_frame(n_engines=120, cycles=90, seed=7):
    """Clearly labelled synthetic demonstration data; replace with NASA C-MAPSS for research results."""
    rng = np.random.default_rng(seed)
    rows = []
    for engine in range(1, n_engines+1):
        life = int(rng.integers(55, cycles+1))
        base = rng.normal(0, .15, 21)
        for c in range(1, life+1):
            degradation = c/life
            settings = [rng.normal(0, .5), rng.normal(0, .3), rng.normal(100, 2)]
            sensors = []
            for j in range(21):
                trend = degradation * (0.8 if j in [1,4,6,9,10,13,18] else 0.18)
                sensors.append(float(100 + base[j]*10 + trend*20 + rng.normal(0, 1.4)))
            rows.append([engine,c,*settings,*sensors,max(0,life-c)])
    return pd.DataFrame(rows, columns=["unit","cycle",*FEATURES,"RUL"])

def load_training_data(path=None):
    if path and os.path.exists(path):
        # NASA C-MAPSS train files are whitespace-delimited and have 26 columns.
        raw = pd.read_csv(path, sep=r"\s+", header=None)
        raw = raw.dropna(axis=1, how="all")
        if raw.shape[1] < 26:
            raise ValueError("Expected a NASA C-MAPSS train file with 26 columns.")
        raw = raw.iloc[:, :26]
        raw.columns = ["unit","cycle","setting_1","setting_2","setting_3"] + [f"sensor_{i}" for i in range(1,22)]
        max_cycle = raw.groupby("unit")["cycle"].max()
        raw["RUL"] = raw.apply(lambda r: max_cycle.loc[r["unit"]] - r["cycle"], axis=1)
        return raw
    return demo_frame()

def train_models(df):
    X = df[FEATURES].replace([np.inf,-np.inf], np.nan).fillna(df[FEATURES].median())
    y = df["RUL"].clip(upper=125)
    # Split by engine to reduce leakage between cycles from the same engine.
    if "unit" in df.columns and df["unit"].nunique() >= 5:
        units = df["unit"].unique()
        train_units, test_units = train_test_split(units, test_size=.2, random_state=42)
        tr = df["unit"].isin(train_units); te = df["unit"].isin(test_units)
        X_train, X_test, y_train, y_test = X.loc[tr], X.loc[te], y.loc[tr], y.loc[te]
    else:
        X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=.2,random_state=42)
    candidates = {
        "Random Forest": RandomForestRegressor(n_estimators=160, max_depth=14, min_samples_leaf=2, random_state=42, n_jobs=-1),
        "Gradient Boosting": HistGradientBoostingRegressor(max_iter=140, learning_rate=.08, random_state=42)
    }
    results, best, best_mae = [], None, float("inf")
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        mae = mean_absolute_error(y_test,pred)
        rmse = mean_squared_error(y_test,pred)**.5
        r2 = r2_score(y_test,pred)
        results.append({"model":name,"mae":round(mae,3),"rmse":round(rmse,3),"r2":round(r2,3)})
        if mae < best_mae:
            best, best_mae = model, mae
    os.makedirs(Config.MODEL_DIR, exist_ok=True)
    joblib.dump({"model":best,"features":FEATURES,"name":min(results,key=lambda x:x["mae"])["model"]},
                os.path.join(Config.MODEL_DIR,"best_rul_model.joblib"))
    joblib.dump(results, os.path.join(Config.MODEL_DIR,"metrics.joblib"))
    return results

def predict_rul(values):
    path = os.path.join(Config.MODEL_DIR,"best_rul_model.joblib")
    if not os.path.exists(path):
        train_models(demo_frame())
    pack = joblib.load(path)
    row = pd.DataFrame([values], columns=FEATURES)
    row = row.replace([np.inf,-np.inf],np.nan).fillna(0)
    rul = max(0.0, float(pack["model"].predict(row)[0]))
    health = "Healthy" if rul > 50 else ("Warning" if rul > 20 else "Critical")
    return rul, health, pack["name"]

def model_metrics():
    path = os.path.join(Config.MODEL_DIR,"metrics.joblib")
    if os.path.exists(path): return joblib.load(path)
    return train_models(demo_frame())

def feature_importance():
    path = os.path.join(Config.MODEL_DIR,"best_rul_model.joblib")
    if not os.path.exists(path): train_models(demo_frame())
    model = joblib.load(path)["model"]
    imp = getattr(model,"feature_importances_",None)
    if imp is None: return []
    return sorted([{"feature":f,"importance":round(float(v),4)} for f,v in zip(FEATURES,imp)],
                  key=lambda x:x["importance"], reverse=True)[:10]
