
---

# Smarter Used Car Pricing with Machine Learning

**An interactive web application for forecasting used-car prices with a stacked machine-learning model.**
The project analyzes nationwide pricing trends and visualizes regional variations across the U.S. market.
It employs a **stacked learning** framework: **Random Forest** and **XGBoost** as base learners, combined through a **Linear Regression** meta-model.

---

## Author

**Kai-Yu Lu**

---

## Features

* **Accurate Price Prediction** – Estimates resale values based on key vehicle attributes (make, model, year, condition, mileage).
* **Comparative Analysis** – Visualizes brand/model price distributions and regional averages.
* **Geographical Insights** – Interactive state-level map for exploring spatial pricing patterns.
* **Inflation-Adjusted Estimates** – All results converted to constant 2025 USD using CPI data (source: *to be specified*).

---

## Tech Stack

| Layer             | Technologies                                                                                      |
| ----------------- | ------------------------------------------------------------------------------------------------- |
| **Frontend**      | Streamlit                                                                                         |
| **Backend / ML**  | Python · scikit-learn · XGBoost · Optuna                                                          |
| **Visualization** | Plotly · Matplotlib                                                                               |
| **Data Source**   | [Kaggle – Vehicle Sales Data](https://www.kaggle.com/datasets/syedanwarafridi/vehicle-sales-data) |
| **Deployment**    | Docker · Local Streamlit execution                                                                |

---

## Quick Start

### 1 · Run Locally

**Requirements:** Python 3.10 or later

```bash
git clone https://github.com/K-YLMike/Smarter-Used-Car-Pricing-with-Machine-Learning.git
cd Smarter-Used-Car-Pricing-with-Machine-Learning
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

#### Download the Model

The trained ensemble model is stored externally due to size limits.
Download `stacked_model.pkl` from Google Drive:
[https://drive.google.com/file/d/1Teu8Zn-keBw3QpYeeiVHUIKQhwP3RDlx/view?usp=sharing](https://drive.google.com/file/d/1Teu8Zn-keBw3QpYeeiVHUIKQhwP3RDlx/view?usp=sharing)

Place it in the project root:

```
Smarter-Used-Car-Pricing-with-Machine-Learning/
└── stacked_model.pkl
```

#### Launch the App

```bash
streamlit run app.py
```

Then open **[http://localhost:8501](http://localhost:8501)** in your browser.

---

### 2 · Run with Docker

Docker Hub image: [takkuli/car-price-predictor](https://hub.docker.com/r/takkuli/car-price-predictor)

**Option A – Prebuilt image (with model included):**

```bash
docker pull takkuli/car-price-predictor
docker run -d -p 8501:8501 --name car-price-predictor takkuli/car-price-predictor
```

**Option B – Mount local model file (if image does not include it):**

```bash
docker run -d -p 8501:8501 \
  -v $PWD/stacked_model.pkl:/app/stacked_model.pkl \
  --name car-price-predictor takkuli/car-price-predictor
```

Visit **[http://localhost:8501](http://localhost:8501)** to access the dashboard.

---

## Additional Information

* **Data Processing & Training** – Full notebooks for preprocessing, EDA, and model training are provided in the `others/` directory.
* **Extra Dependencies** (for experimentation):

  ```bash
  pip install tabulate optuna xgboost lightgbm catboost
  ```

---

## Notes

* Maintain consistency between the environment and `requirements.txt` versions used in `app.py`.
* Specify the CPI data source used for inflation adjustment (recommended: BLS CPI-U or FRED series).
* For cloud deployment, the app can be hosted via Streamlit Community Cloud, Railway, Fly.io, or Docker-based infrastructure.

---