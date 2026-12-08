# 🏠 Real Estate Price Prediction Portal

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40.1-FF4B4B?logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3.2-F7931E?logo=scikit-learn&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white)
![Status](https://img.shields.io/badge/Type-Academic%20Project-lightgrey)

A machine-learning powered web portal that estimates Indian residential property prices from property details, with user accounts, prediction history, market analysis reports and an admin dashboard.

---

## 📌 Project Overview

Property prices depend on many factors — city, locality, area, BHK, age, furnishing and amenities. This project trains regression models on a dataset of **9,000 Indian property listings** and exposes the best model through a **Streamlit** web interface.

Users can register, log in, predict prices, save favourites, and view location-wise market reports (including a downloadable PDF). Admins get a dashboard for user management, prediction analytics, model information and dataset information.

## ✨ Key Features

**User module**
- 🔐 Registration and login
- 🏠 Property price prediction from 14 input features
- 📜 Prediction history and ⭐ favourites
- 👤 User profile
- 📊 Property Market Report — location comparison, budget-friendly locations, locality analysis, price-range trends
- 📥 PDF report download (ReportLab)

**Admin module**
- 📊 Dashboard with system statistics
- 👥 User management
- 📈 Prediction analytics
- 🤖 Model information and 📂 dataset information

## 🧰 Technologies Used

| Area | Tools |
|---|---|
| Language | Python |
| Web UI | Streamlit, custom CSS |
| Machine learning | scikit-learn (Random Forest, Extra Trees, Gradient Boosting), joblib |
| Data | pandas, numpy |
| Visualisation | Plotly, Matplotlib |
| Reports | ReportLab (PDF) |
| Database | SQLite |

## 🏗️ Project Architecture

```text
┌──────────────┐    ┌───────────────────┐    ┌────────────────────┐
│  Streamlit   │───▶│  views/ (user &   │───▶│  database/ (SQLite)│
│  app.py      │    │  admin pages)     │    │  users, predictions│
└──────┬───────┘    └─────────┬─────────┘    │  favorites         │
       │                      │              └────────────────────┘
       ▼                      ▼
┌──────────────┐    ┌───────────────────┐
│authentication│    │ model/predict.py  │──▶ housing_model.pkl
│ login/register│   │ (loads model +    │    preprocessor.pkl
└──────────────┘    │  preprocessor)    │
                    └───────────────────┘
```

**ML pipeline:** `dataset/house_prices_india.csv` → `model/preprocessing.py` (preprocessor) → `model/train_model.py` (compares three regressors, saves the best model) → `model/predict.py` (used by the app).

**Reported model results** (from the original project documentation):

| Model | R² Score | MAE | RMSE |
|---|---:|---:|---:|
| Random Forest | 0.8684 | ₹44,591.85 | ₹66,179.76 |
| Extra Trees | 0.8678 | ₹44,432.51 | ₹66,339.11 |
| Gradient Boosting | 0.8517 | ₹48,191.08 | ₹70,270.30 |

## 📁 Folder Structure

```text
Real-Estate-Price-Prediction-Portal/
├── app.py                    # Streamlit entry point
├── requirements.txt
├── report.docx               # Project report (plain-text/Markdown content)
├── assets/
│   └── style.css
├── authentication/           # login, register, logout, password hashing
├── database/
│   ├── database.py           # SQLite connection
│   ├── create_tables.py      # creates users, predictions, favorites tables
│   ├── create_admin.py       # creates the first admin account
│   ├── auth_db.py · user_db.py · prediction_db.py
├── dataset/
│   └── house_prices_india.csv
├── model/
│   ├── preprocessing.py · train_model.py · predict.py
│   ├── evaluate_model.py · eda.py · correlation.py
│   ├── check_dataset.py · feature_engineering.py
│   ├── housing_model.pkl     # trained model
│   └── preprocessor.pkl      # fitted preprocessor
└── views/
    ├── login_page.py · register_page.py · prediction_page.py
    ├── user/                 # dashboard, predict_price, history, profile, property_report
    └── admin/                # dashboard, users, predictions
```

## ⚙️ Installation

```bash
# 1. Clone
git clone https://github.com/<your-username>/Real-Estate-Price-Prediction-Portal.git
cd Real-Estate-Price-Prediction-Portal

# 2. Create & activate a virtual environment (Python 3.11 recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## ▶️ How to Run Locally

The local SQLite database is **not** included in the repository (it holds user accounts), so create it first:

```bash
# Run these from the project root
python -m database.create_tables     # creates the database and tables
python -m database.create_admin      # creates the first admin account
streamlit run app.py
```

Then open `http://localhost:8501`.

> ⚠️ `database/create_admin.py` creates an admin with a default username and password defined in that file. **Log in and change the credentials (or edit the script before running it) before any real deployment.**

The trained model files (`housing_model.pkl`, `preprocessor.pkl`) are included, so retraining is optional. To retrain: `python model/train_model.py`.

## 🔑 Environment Variables

This project does **not** require any environment variables or API keys. No `.env` file is needed.

## 🖼️ Screenshots

| Login | Predict Price |
|---|---|
| ![Login](screenshots/login.png) | ![Predict](screenshots/predict.png) |

| Market Report | Admin Dashboard |
|---|---|
| ![Report](screenshots/report.png) | ![Admin](screenshots/admin.png) |

> _Add your screenshots to a `screenshots/` folder and update the file names above._

## 📝 Notes

- Some exploratory scripts in `model/` (`eda.py`, `check_dataset.py`, `correlation.py`, `evaluate_model.py`, `feature_engineering.py`) refer to dataset files (`house_prices.csv`, `housing.csv`, `house_prices_clean.csv`) that are not part of this repository. They are kept unchanged from the original project; the main app, `preprocessing.py` and `train_model.py` use `house_prices_india.csv`.
- This README's setup commands were written from reading the code; they have not been run end-to-end by the repository preparer.

## 🚀 Future Improvements

- Use salted password hashing (e.g. bcrypt/argon2) instead of plain SHA-256
- Move the default admin credentials to environment variables
- Add unit tests and a CI workflow (GitHub Actions)
- Add model explainability (feature importance / SHAP) in the UI
- Containerise with Docker and deploy to Streamlit Community Cloud
- Add more cities and automated dataset refresh

## 👨‍💻 Author

**Your Name**
- 🎓 Your College / Course — _e.g. TYBCA_
- 📧 your.email@example.com
- 🔗 [LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)

## 📄 License

Add a license of your choice (e.g. MIT) — see [choosealicense.com](https://choosealicense.com/).
