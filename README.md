# 📚 StudyPulse — AI Student Performance Predictor

A Streamlit web app that collects daily student data, predicts performance using Claude AI, and shows date-wise analytics.

## 📁 Folder Structure

```
studypulse/
├── app.py                  ← Main entry point (run this)
├── requirements.txt        ← Python dependencies
├── .streamlit/
│   └── config.toml         ← Dark theme config
├── assets/
│   └── style.css           ← Custom CSS styles
├── utils/
│   ├── __init__.py
│   ├── auth.py             ← Login / Register / Logout logic
│   ├── storage.py          ← Read/write users.json
│   └── ai_engine.py        ← Claude AI prediction call
├── pages/
│   ├── __init__.py
│   ├── home.py             ← Home dashboard
│   ├── predict.py          ← Prediction form + AI results
│   ├── analytics.py        ← Charts (trend, bar, radar)
│   └── profile.py          ← Student profile + full history
└── data/
    └── users.json          ← Auto-created on first register
```

## 🚀 Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Anthropic API key (optional but recommended)
```bash
# Windows
set ANTHROPIC_API_KEY=your_key_here

# Mac / Linux
export ANTHROPIC_API_KEY=your_key_here
```
> Without a key, the app uses a built-in rule-based engine as fallback — it still works!

### 3. Run the app
```bash
streamlit run app.py
```

### 4. Open in browser
Streamlit will print a local URL, usually: `http://localhost:8501`

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Auth | Register, Login, Logout with hashed passwords |
| 🏠 Home | Welcome screen, KPIs, recent session history |
| 🔮 Predict | Sliders for 5 subjects + study/sleep input → AI analysis |
| 📊 Analytics | Daily trend line, subject bar chart, radar chart |
| 👤 Profile | Student info, best score, full session log with expandable details |
| 💾 Storage | All data saved locally in `data/users.json` |
| 🌙 Dark theme | Configured via `.streamlit/config.toml` |

## 🔑 Getting an Anthropic API Key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign up / log in
3. Navigate to **API Keys** and create one
4. Set it as the environment variable above
