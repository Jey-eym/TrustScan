# QR Shield

Check a QR code before you trust it. Rule-based checks for links and other codes, plus the team's Random Forest model for payment QR codes.

**Python 3.14:** scikit-learn 1.6.1 (used for training) has no 3.14 build, so `requirements.txt` installs a newer prebuilt scikit-learn there. It loads the model with a version warning and gave identical scores on the 8 payment test codes. Use Python 3.12/3.13 for the exact training version.

**Windows, easiest:** double-click `run_app.bat` (needs Python 3.12 or 3.13).

**Manual:**
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Structure
```
app.py                  Scanner page (entry point)
pages/                  2_Model_Performance.py, 3_How_it_works.py
ui/                     styles.py (theme + CSS), components.py (widgets), state.py (session)
qrshield/               core logic, no UI code
  rules.py              rule-based checks for links, Wi-Fi, calls, crypto...
  decoder.py            read text from a QR image (OpenCV)
  payment_model.py      bridge to the ML model
  service.py            routes a decoded value to the right analyser
  model_results.py      numbers copied from the training notebook
  evaluation.py         runs the bundled test set
models/                 the team's model (.joblib, qr_scanner.py, model card)
assets/figures/         charts exported from the notebook
tests/                  run_tests.py and test_set/ (19 QR images + labels.csv)
website/                the HTML/CSS/JS version
.streamlit/config.toml  theme and server settings
```
Command-line test: `python -m tests.run_tests`
