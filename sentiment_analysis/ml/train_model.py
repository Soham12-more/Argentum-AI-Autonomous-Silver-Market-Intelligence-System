from sklearn.ensemble import RandomForestClassifier
import joblib

def train_model(X, y):
    """
    Custom-trained ML model for Silver narrative phase prediction.
    """

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=42
    )

    model.fit(X, y)

    joblib.dump(model, "ml/model.pkl")
    return model
