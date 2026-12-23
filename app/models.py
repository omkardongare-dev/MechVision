import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from app.services import load_training_data, train_models, model_metrics, feature_importance
models_bp = Blueprint("models", __name__)

@models_bp.route("/")
def overview():
    if not session.get("user"): return redirect(url_for("auth.login"))
    return render_template("models.html", metrics=model_metrics(), importance=feature_importance())

@models_bp.route("/train", methods=["POST"])
def train():
    if not session.get("user"): return redirect(url_for("auth.login"))
    file = request.files.get("dataset")
    path = None
    if file and file.filename:
        filename = secure_filename(file.filename)
        if not (filename.endswith(".txt") or filename.endswith(".csv")):
            flash("Upload a NASA C-MAPSS .txt or compatible CSV file.","error")
            return redirect(url_for("models.overview"))
        path = os.path.join(current_app.config["DATA_DIR"], filename)
        file.save(path)
    try:
        df = load_training_data(path)
        results = train_models(df)
        flash("Training completed. The best model and evaluation metrics have been saved.","success")
    except Exception as e:
        flash(f"Training failed: {e}","error")
    return redirect(url_for("models.overview"))
