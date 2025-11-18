import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import matplotlib.pyplot as plt

df = pd.read_csv("daily_summary.csv")

df = df.dropna()

hrv_median = df["HRV"].median()
df["StressLabel"] = (df["HRV"] < hrv_median).astype(int)

features = ["RestingHR", "Steps", "Sleep", "Energy"]
X = df[features]
y = df["StressLabel"]

X_train, X_test, y_train, y_test = train_test_split(X, y, stratify=y, test_size=0.2, random_state=42)

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

y_pred = clf.predict(X_test)
print("\n=== Stress Classification Report ===")
print(classification_report(y_test, y_pred, target_names=["Low Stress", "High Stress"]))

importances = clf.feature_importances_
plt.figure(figsize=(8, 4))
plt.barh(features, importances)
plt.title("Feature Importance in Stress Classification (Random Forest)")
plt.xlabel("Importance Score")
plt.tight_layout()
plt.show()
