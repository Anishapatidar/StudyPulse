import pandas as pd
import numpy as np
import joblib, os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split

MODEL_PATH = "data/student_model.pkl"

def train_and_save():
    np.random.seed(42)
    n = 1200

    study_time  = np.random.randint(1, 5, n)
    failures    = np.random.randint(0, 4, n)
    absences    = np.random.randint(0, 30, n)
    health      = np.random.randint(1, 6, n)
    free_time   = np.random.randint(1, 6, n)
    go_out      = np.random.randint(1, 6, n)
    dalc        = np.random.randint(1, 6, n)
    walc        = np.random.randint(1, 6, n)
    fam_support = np.random.randint(1, 6, n)
    internet    = np.random.randint(0, 2, n)
    higher_edu  = np.random.randint(0, 2, n)
    g1          = np.random.randint(5, 20, n)
    g2          = np.random.randint(5, 20, n)

    g3 = (
        g1 * 0.25 + g2 * 0.35
        + study_time * 1.2
        - failures * 2.5
        - absences * 0.15
        + health * 0.4
        + fam_support * 0.3
        + internet * 0.5
        + higher_edu * 0.8
        - dalc * 0.3
        - walc * 0.2
        + np.random.normal(0, 1, n)
    ).clip(0, 20)

    def to_cat(g):
        if g >= 16:   return "Excellent"
        elif g >= 13: return "Good"
        elif g >= 10: return "Average"
        else:         return "Needs Improvement"

    labels = [to_cat(g) for g in g3]

    df = pd.DataFrame({
        "study_time": study_time, "failures": failures,
        "absences": absences,     "health": health,
        "free_time": free_time,   "go_out": go_out,
        "dalc": dalc,             "walc": walc,
        "fam_support": fam_support, "internet": internet,
        "higher_edu": higher_edu, "g1": g1, "g2": g2,
        "label": labels
    })

    X = df.drop("label", axis=1)
    y = df["label"]

    le = LabelEncoder()
    y_enc = le.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_enc, test_size=0.2, random_state=42)

    clf = RandomForestClassifier(
        n_estimators=200, max_depth=8,
        random_state=42, n_jobs=-1)
    clf.fit(X_train, y_train)
    acc = clf.score(X_test, y_test)

    os.makedirs("data", exist_ok=True)
    joblib.dump({
        "model": clf,
        "encoder": le,
        "accuracy": round(acc * 100, 1)
    }, MODEL_PATH)
    return round(acc * 100, 1)


def get_or_train():
    if not os.path.exists(MODEL_PATH):
        train_and_save()
    return joblib.load(MODEL_PATH)