# Insurance Premium Category Predictor

## 1. Executive summary

This project predicts an insurance premium category (`Low`, `Medium`, or `High`) from a person's demographic, lifestyle, income, and location information. A trained scikit-learn pipeline is served through a FastAPI endpoint. A Streamlit web interface collects the user's inputs, sends them to the API, and displays the returned category.

The project is a local demonstration/prototype. Its current dataset contains 100 rows, so its reported validation score should not be treated as evidence of real-world insurance pricing accuracy.

## 2. Goals and user workflow

The application is intended to:

1. Collect age, weight, height, annual income in LPA, smoker status, city, and occupation.
2. Derive model features from those values.
3. Use a trained classifier to estimate a premium category.
4. Present the category in a browser-based interface.

The flow is:

`Browser (Streamlit) → POST /predict (FastAPI) → feature derivation → model.pkl → JSON prediction → Streamlit result`

## 3. Project components

| File | Purpose |
|---|---|
| `frontend.py` | Streamlit UI, input collection, API request, result/error display, and visual styling. |
| `app.py` | Insurance prediction API, input validation, derived features, and model inference. |
| `model.pkl` | Serialized fitted scikit-learn preprocessing/classification pipeline. |
| `insurance.csv` | Local training/evaluation dataset. |
| `fastapi_ml_model.ipynb` | Notebook that explores features, trains/evaluates the pipeline, and saves `model.pkl`. |
| `pyproject.toml` / `uv.lock` | Project metadata, dependencies, and locked environment. |
| `main.py` | A separate patient-record CRUD API; it is not the API used by the insurance frontend. |

## 4. Data and features

The CSV has 100 records and eight columns:

- Raw inputs: `age`, `weight`, `height`, `income_lpa`, `smoker`, `city`, and `occupation`
- Target: `insurance_premium_category`

The target distribution is approximately balanced:

| Category | Rows | Share |
|---|---:|---:|
| High | 33 | 33% |
| Low | 34 | 34% |
| Medium | 33 | 33% |

The model uses six features:

1. **BMI:** `weight / height²`
2. **Age group:** `young` below 25; `adult` from 25 to under 45; `middle_aged` from 45 to under 60; otherwise `senior`.
3. **Lifestyle risk:** `high` when the person smokes and BMI is above 30; `medium` when the person smokes or BMI is above 27; otherwise `low`.
4. **City tier:** tier 1 for the cities listed as major metros in `app.py`, tier 2 for the listed secondary cities, and tier 3 for all other city names.
5. **Annual income in LPA**
6. **Occupation**

Categorical fields (age group, lifestyle risk, occupation, and city tier) are one-hot encoded. BMI and income are passed through as numeric features.

## 5. Model and evaluation

The notebook trains a scikit-learn `Pipeline` containing a `ColumnTransformer` and a `RandomForestClassifier` (`random_state=42`). The notebook uses an 80/20 train/test split with `random_state=1`.

The recorded and reproduced holdout accuracy is **90% on 20 test rows**. The reproduced class-level results were:

| Category | Precision | Recall | F1 score | Test rows |
|---|---:|---:|---:|---:|
| High | 1.00 | 0.86 | 0.92 | 7 |
| Low | 0.80 | 1.00 | 0.89 | 4 |
| Medium | 0.89 | 0.89 | 0.89 | 9 |

This is a small single holdout split, not a robust estimate of performance on new populations. The dataset provenance is not documented in the project. The score should therefore be presented as a notebook result, not a guarantee of prediction quality.

## 6. API and interface

### FastAPI

- `GET /` returns a welcome message.
- `POST /predict` validates the request with Pydantic, derives the six model features, invokes the loaded model, and returns JSON in the form:

```json
{"predicted_category": "Low"}
```

The allowed occupations are `retired`, `freelancer`, `student`, `government_job`, `business_owner`, `unemployed`, and `private_job`. Age must be greater than 0 and below 120; income, weight, and height must be positive. The API requires height to be below 2.5 metres.

### Streamlit

The interface collects the same user inputs and posts them to `http://127.0.0.1:8000/predict`. It displays the predicted category and reports connection, HTTP, invalid-URL, or unexpected-response errors. The current model/API contract returns only a category; it does not provide confidence scores or class probabilities.

The UI has a dark navy gradient, a bordered panel, and blue-to-violet action-button styling. These presentation styles do not change prediction logic.

## 7. Running locally

Run commands from the `FastApi2` project directory so that `app.py` can find `model.pkl`.

**Terminal 1 — start the API:**

```powershell
uv run uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — start the web interface:**

```powershell
uv run streamlit run frontend.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`. The API can also be explored at `http://127.0.0.1:8000/docs`.

## 8. Environment and implementation notes

The inspected environment uses Python 3.13.15 and scikit-learn 1.10.0. `pyproject.toml` declares Python `>=3.13`. The checked-in `requirements.txt` also contains a `python>=3.14` line, which conflicts with that metadata and is not a normal package requirement. Prefer the project metadata and lockfile (`uv sync`) until the requirements files are made consistent.

The insurance frontend must be paired with `app.py` (`uvicorn app:app`), not `main.py`. Both files define a FastAPI application, but `main.py` contains a separate patient-management API and does not implement `/predict`.

## 9. Limitations and recommended next steps

- **Dataset size and provenance:** document the data source, consent/privacy basis, and intended population; collect a larger, representative dataset before drawing practical conclusions.
- **Evaluation:** use repeated or stratified cross-validation and an external holdout set; report per-class metrics and confusion matrices alongside accuracy.
- **Input consistency:** the frontend permits a height of exactly 2.5 m, while the API requires height to be strictly less than 2.5 m. Align these boundaries to avoid a validation error at that value.
- **Location handling:** city tiering is a hard-coded list and exact string matching; consider normalized input and an explicit, maintained location mapping.
- **Model response:** expose confidence/probabilities only if they are calculated and validated by the model/API, and label them carefully.
- **Deployment:** add configuration for the API URL, production server settings, monitoring, and appropriate security/privacy controls before exposing the service publicly.
- **Model file:** only load trusted `model.pkl` files; pickle deserialization is unsafe for untrusted artifacts.
- **Intended use:** this prototype is educational and should not be used as an actual insurance quote or underwriting decision.

## 10. Verification performed for this report

- Parsed the Streamlit frontend successfully.
- Called the FastAPI prediction function with a representative valid input and confirmed it returned HTTP 200 with a `predicted_category`.
- Reproduced the notebook's 90% holdout accuracy and class-level metrics from the saved model and local CSV.
