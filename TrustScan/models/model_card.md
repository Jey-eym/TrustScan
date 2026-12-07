# Model card: QR Security Scanner v1.0.0
- Task: classify a decoded payment QR payload as benign or malicious
- Model: Random Forest, params {'n_estimators': 50, 'min_samples_leaf': 5, 'max_features': 4, 'max_depth': 12, 'random_state': 42, 'n_jobs': -1}
- Features (16): payload_len, acct_len, ref_len, merchant_name_len, city_len, digit_ratio, acct_9run, run789_acct, run789_other, has_http, has_DEAD, name_len, name_dots, name_starts_com, acct_id_len, acct_id_run_any
- Training data: 100000 rows (train + test of the augmented dataset). Synthetic (BanglaQR-Quish plus generated pairs).
- Decision threshold: 0.5 (suspicious from 0.2)
- Held-out test metrics (model trained on train only, threshold 0.5): {'threshold': 0.5, 'accuracy': 0.9938, 'precision': 0.988, 'recall': 0.9996, 'f1': 0.9938, 'auc': np.float64(0.9998), 'TN': 9879, 'FP': 121, 'FN': 4, 'TP': 9996}
- Library: scikit-learn 1.6.1
## Known limits
- Data is synthetic and the tampering leaves artificial markers. Real attacks may look different.
- Structure-only accuracy (no marker features) was much lower in the exam experiments.
- Leave-one-provider-out showed weaker transfer to an unseen provider (tallypay).
- The model reads decoded text only. It cannot judge the printed code, the shop, or the sender.
