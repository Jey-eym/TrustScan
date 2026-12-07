"""Results copied from the team's notebook (Exam3_QR_Security_Scanner_Augmented.ipynb).
Synthetic data: BanglaQR-Quish (50,000) + 50,000 augmented rows; 80,000 train / 20,000 test."""

DATASET = {"rows": 100_000, "train": 80_000, "test": 20_000, "original": 50_000, "augmented": 50_000}

# Held-out test set, threshold 0.5 (malicious = positive class)
CONFIGS = [
    {"Config": "A  default", "Precision": 0.9913, "Recall": 0.9935, "F1": 0.9924, "False alarms": 87, "Missed attacks": 65},
    {"Config": "B  regularized", "Precision": 0.9862, "Recall": 0.9341, "F1": 0.9594, "False alarms": 131, "Missed attacks": 659},
    {"Config": "C  tuned (used in app)", "Precision": 0.9880, "Recall": 0.9996, "F1": 0.9938, "False alarms": 121, "Missed attacks": 4},
]
RECALL_BY_ATTACK = {"aug_acct_length": 1.0, "aug_acct_run": 0.9969, "aug_url_bare": 1.0, "aug_url_scheme": 1.0,
                    "payment_redirection": 1.0, "provider_gui_url_injection": 1.0}
BY_PROVIDER = [("bkash", 0.9934), ("dbbl_nexuspay", 0.9949), ("mtb", 0.9957), ("nagad", 0.9933), ("tallypay", 0.9913)]

# Reality checks: scores drop sharply once the artificial markers or the familiar data are gone
STRESS = [
    {"Test": "Normal test set (all 16 features)", "Accuracy": 0.9938, "Recall": 0.9996},
    {"Test": "Remove all marker features (structure only)", "Accuracy": 0.8054, "Recall": None},
    {"Test": "Train on augmented, test on original (structure only)", "Accuracy": 0.7469, "Recall": 0.5253},
    {"Test": "Train on original, test on augmented (all 16)", "Accuracy": 0.6256, "Recall": 0.2513},
    {"Test": "Train on original, test on augmented (structure only)", "Accuracy": 0.6314, "Recall": 0.3872},
]
LEAVE_ONE_PROVIDER_OUT = [("bkash", 0.5000, 0.9643), ("dbbl_nexuspay", 0.5000, 0.9006), ("mtb", 0.4900, 0.8388),
                          ("nagad", 0.9211, 0.9991), ("tallypay", 0.5000, 0.3246)]  # (held out, accuracy, AUC), all 16 features

FIGURES = [("09_aug_confusion_matrices.png", "Confusion matrices for the three configurations"),
           ("09_aug_roc_curves.png", "ROC curves on the test set"),
           ("09_aug_feature_importance.png", "Which features the model relies on"),
           ("09_aug_model_comparison.png", "Configuration comparison"),
           ("09_aug_cv_mean_std.png", "Cross-validation: mean and spread"),
           ("09_aug_depth_curve.png", "Effect of tree depth")]
