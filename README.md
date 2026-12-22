# 📚 StudyPulse

A Streamlit web app that helps students track their study habits, predict their performance category and see their progress over time.

## ✨ Features

- **AI Predict:** enter subject scores, study hours and sleep hours to get study insights and suggestions from Claude. Without an API key, built-in rules are used instead.
- **ML Grade Predictor:** a Random Forest model (300 trees) predicts one of four categories: Excellent, Good, Average or Needs Improvement.
- **Goal Tracker:** set and follow academic targets.
- **Analytics:** score trend, subject analysis, radar and focus charts.
- **Peer Comparison:** anonymous percentile ranking among registered users.
- **Weekly Report** and **student profile** with session history.

## 🛠️ Tech Stack

Python · Streamlit · scikit-learn · pandas · NumPy · Plotly · Anthropic Claude API

## 🚀 Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

To enable Claude insights, set the `ANTHROPIC_API_KEY` environment variable before running the app.

## 📁 Project Structure

```
StudyPulse/
├── app.py              # Main application
├── requirements.txt    # Dependencies
├── assets/             # Styling
├── data/               # Trained model (user data is created at runtime)
├── ml/                 # Model training and prediction modules
└── utils/              # Login, storage and AI helper modules
```

## ⚠️ Limitations

- The model is trained on **synthetic (generated) data**, so its accuracy doesn't show how well it would predict real students' results.
- User data is stored in a local JSON file, which suits a demo but not production use.