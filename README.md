# Predictive Maintenance & Engine Health Intelligence System

A Flask-based predictive-maintenance learning project with registration/login, a responsive dashboard, RUL prediction, prediction history, model comparison, feature importance, and a NASA C-MAPSS-compatible training workflow.

## Important dataset note
The application can run immediately using a clearly labelled **synthetic demonstration dataset** so you can explore the UI and pipeline. Synthetic demo metrics are not research results and must not be presented as NASA benchmark performance. For real experiments, download NASA C-MAPSS and train using `train_FD001.txt`. The test file's official RUL labels require a separate evaluation workflow; this starter app focuses on training/evaluating held-out engines from the training file.

## Features
- User registration and login; password hashing; per-user prediction history.
- Dashboard with prediction counts, critical count, average RUL and recent activity.
- Manual sensor input form (3 operating settings + 21 sensor fields).
- RUL regression with Random Forest and HistGradientBoosting comparison.
- Engine health bands derived from RUL thresholds (Healthy > 50, Warning > 20, otherwise Critical); these are configurable demo thresholds, not certified safety thresholds.
- Evaluation metrics: MAE, RMSE, R².
- Feature importance for tree-based models.
- Upload NASA C-MAPSS training `.txt` file to train on real data.
- Responsive dark professional interface.

## Run on Windows
1. Install Python 3.10 or newer (3.11 recommended).
2. Extract the ZIP and open the project folder in VS Code.
3. Open Terminal in the project folder.
4. Create a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```
5. Install dependencies:
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
   If PyTorch or XGBoost installation fails on your machine, use the core requirements below:
   `pip install Flask numpy pandas scikit-learn matplotlib seaborn statsmodels joblib`
6. Start:
   ```powershell
   python run.py
   ```
7. Open `http://127.0.0.1:5000`.
8. Register an account and sign in.

## Run on macOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

## Use NASA C-MAPSS
1. Download the C-MAPSS dataset from NASA's Prognostics Data Repository.
2. Extract `train_FD001.txt`.
3. Sign in and open **Model Lab**.
4. Upload `train_FD001.txt` and choose **Train models**.
5. Review MAE, RMSE and R² on the Model Lab page.
6. Use the Predict page to enter sensor values and save predictions.

NASA C-MAPSS has 26 columns: unit, cycle, 3 operational settings, and 21 sensors. The training RUL target is computed per engine as max cycle minus current cycle. This starter implementation does not apply the common capped-RUL target or operating-condition normalization; these are worthwhile extensions for a stronger research-grade implementation.

## Project structure
```text
app/
  auth.py          Registration, login, logout
  dashboard.py     Dashboard metrics and activity
  db.py            SQLite database
  engines.py       RUL predictions and history
  models.py        Model Lab and training upload
  services.py      Data loading, training, metrics, inference
  templates/       Jinja pages
  static/          CSS and JavaScript
data/              SQLite DB and uploaded dataset
models/            Saved models and metrics
notebooks/         Add EDA and experiments here
reports/           Add model evaluation reports here
```

## Security and production notes
- Change `SECRET_KEY` through an environment variable before deployment.
- This is an educational prototype, not an aviation-certified maintenance system.
- Add CSRF protection, rate limiting, secure cookies, email verification, role management and production database migrations before public deployment.
- Do not expose this development server directly to the public internet.
