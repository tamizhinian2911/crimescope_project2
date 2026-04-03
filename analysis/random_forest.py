import os
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
from core.models import Crime, Prediction
from data_pipeline.mongo_connection import crimes_collection, predictions_collection

MODEL_PATH   = os.path.join(os.path.dirname(__file__), 'rf_model.pkl')
ENCODER_PATH = os.path.join(os.path.dirname(__file__), 'label_encoder.pkl')


def risk_label(crime_type):
    critical = {'WEAPONS VIOLATION', 'CRIM SEXUAL ASSAULT', 'HUMAN TRAFFICKING'}
    high     = {'HOMICIDE', 'ASSAULT', 'ROBBERY', 'KIDNAPPING', 'ARSON'}
    medium   = {'BURGLARY', 'MOTOR VEHICLE THEFT', 'BATTERY', 'STALKING'}
    t = str(crime_type).upper()
    if t in critical: return 'CRITICAL'
    if t in high:     return 'HIGH'
    if t in medium:   return 'MEDIUM'
    return 'LOW'


def build_features(df):
    df = df.copy()
    df['district_enc']   = pd.Categorical(df['district']).codes
    df['crime_type_enc'] = pd.Categorical(df['crime_type']).codes
    df['cluster_id']     = df.get('cluster_id', pd.Series([-1] * len(df)))
    df['cluster_id']     = df['cluster_id'].fillna(-1).replace(-1, 9999).astype(int)
    return df


def train_model(limit=30000):
    print("🌲 Loading training data...")
    qs = (Crime.objects.filter(latitude__isnull=False)
          .values('case_number', 'crime_type', 'district',
                  'hour', 'month', 'year', 'latitude', 'longitude')
          [:limit])
    df = pd.DataFrame(list(qs))
    if df.empty:
        print("❌ No data. Run load_crime_data first.")
        return

    col = crimes_collection()
    cluster_map = {
        d['original_id']: d.get('cluster_id', -1)
        for d in col.find({}, {'original_id': 1, 'cluster_id': 1})
    }
    df['cluster_id'] = df['case_number'].map(cluster_map).fillna(-1)
    df = build_features(df)

    le = LabelEncoder()
    y  = le.fit_transform(df['crime_type'])
    X  = df[['hour', 'month', 'year', 'district_enc',
              'cluster_id', 'latitude', 'longitude']].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print(f"   Training on {len(X_train)} samples...")
    clf = RandomForestClassifier(
        n_estimators=200, max_depth=20,
        min_samples_split=5, random_state=42, n_jobs=-1
    )
    clf.fit(X_train, y_train)

    y_pred   = clf.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n📊 Accuracy: {accuracy * 100:.2f}%")
    print(classification_report(y_test, y_pred, zero_division=0))
    
    joblib.dump(clf, MODEL_PATH)
    joblib.dump(le,  ENCODER_PATH)
    print(f"✅ Model saved.\n")
    return clf, le, accuracy


def run_predictions(limit=10000):
    print("🔮 Running predictions...")
    if not os.path.exists(MODEL_PATH):
        print("❌ No model found. Run train_model() first.")
        return

    clf = joblib.load(MODEL_PATH)
    le  = joblib.load(ENCODER_PATH)

    qs = (Crime.objects.filter(latitude__isnull=False)
          .values('case_number', 'crime_type', 'district',
                  'hour', 'month', 'year', 'latitude', 'longitude')
          [:limit])
    df = pd.DataFrame(list(qs))

    col = crimes_collection()
    cluster_map = {
        d['original_id']: d.get('cluster_id', -1)
        for d in col.find({}, {'original_id': 1, 'cluster_id': 1})
    }
    df['cluster_id'] = df['case_number'].map(cluster_map).fillna(-1)
    df = build_features(df)

    X          = df[['hour', 'month', 'year', 'district_enc',
                      'cluster_id', 'latitude', 'longitude']].values
    y_pred     = clf.predict(X)
    y_prob     = clf.predict_proba(X).max(axis=1)
    pred_types = le.inverse_transform(y_pred)

    # Save → MySQL
    Prediction.objects.all().delete()
    Prediction.objects.bulk_create([
        Prediction(
            case_number    = df.iloc[i]['case_number'],
            predicted_type = pred_types[i],
            risk_level     = risk_label(pred_types[i]),
            confidence     = round(float(y_prob[i]), 4),
            district       = str(df.iloc[i]['district']),
        ) for i in range(len(df))
    ], batch_size=1000)
    print(f"   ✅ {len(df)} predictions → MySQL")

    # Save → MongoDB
    pcol = predictions_collection()
    pcol.drop()
    mongo_preds = [{
        "original_id"    : str(df.iloc[i]['case_number']),
        "predicted_type" : pred_types[i],
        "risk_level"     : risk_label(pred_types[i]),
        "confidence"     : round(float(y_prob[i]), 4),
    } for i in range(len(df))]
    if mongo_preds:
        pcol.insert_many(mongo_preds)
    for doc in mongo_preds:
        col.update_one(
            {"original_id": doc["original_id"]},
            {"$set": {"risk_level": doc["risk_level"]}}
        )
    print(f"   ✅ Predictions → MongoDB\n🎉 Done!\n")