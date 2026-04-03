import numpy as np
from sklearn.metrics import (accuracy_score, f1_score,
                             precision_score, recall_score,
                             confusion_matrix)


def evaluate_predictions(y_true, y_pred):
    return {
        'accuracy'        : round(accuracy_score(y_true, y_pred) * 100, 2),
        'f1_score'        : round(f1_score(y_true, y_pred, average='weighted',
                                           zero_division=0) * 100, 2),
        'precision'       : round(precision_score(y_true, y_pred, average='weighted',
                                                  zero_division=0) * 100, 2),
        'recall'          : round(recall_score(y_true, y_pred, average='weighted',
                                               zero_division=0) * 100, 2),
        'confusion_matrix': confusion_matrix(y_true, y_pred).tolist(),
    }


def feature_importance_report(clf, feature_names):
    importances = clf.feature_importances_
    indices     = np.argsort(importances)[::-1]
    return [
        {'feature': feature_names[i], 'importance': round(float(importances[i]), 4)}
        for i in indices
    ]