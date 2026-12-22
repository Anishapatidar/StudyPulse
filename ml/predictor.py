import numpy as np
from ml.train_model import get_or_train

FEATURE_ORDER = [
    "study_time","failures","absences","health",
    "free_time","go_out","dalc","walc",
    "fam_support","internet","higher_edu","g1","g2"
]

def predict_performance(inputs: dict) -> dict:
    """
    inputs: dict with keys matching FEATURE_ORDER
    returns: { status, confidence, probabilities, feature_importance }
    """
    bundle = get_or_train()
    clf = bundle["model"]
    le  = bundle["encoder"]
    acc = bundle["accuracy"]

    X = np.array([[inputs[f] for f in FEATURE_ORDER]])
    pred_enc  = clf.predict(X)[0]
    pred_proba = clf.predict_proba(X)[0]

    classes = le.inverse_transform(range(len(le.classes_)))
    proba_dict = {cls: round(float(p)*100, 1) for cls, p in zip(classes, pred_proba)}

    importances = clf.feature_importances_
    feat_imp = sorted(zip(FEATURE_ORDER, importances),
                      key=lambda x: x[1], reverse=True)[:5]

    return {
        "status":       le.inverse_transform([pred_enc])[0],
        "confidence":   round(float(max(pred_proba)) * 100, 1),
        "probabilities": proba_dict,
        "top_features": feat_imp,
        "model_accuracy": acc
    }