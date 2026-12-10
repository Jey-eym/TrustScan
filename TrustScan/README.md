# 🛡️ TrustScan

**Check a QR code before you trust it.** TrustScan reads a QR code from your camera, an uploaded image or pasted text and reports whether it looks **Valid**, **Suspicious** or a **Scam**, with a risk score, the reasons behind it and advice on what to do. It never opens the link.

Two analysers work together:

| Content of the QR code | Analyser | Based on |
|---|---|---|
| Links, Wi-Fi, calls, texts, email, crypto, plain text | **Rule-based checks** | Fixed rules (HTTPS, look-alike domains, shorteners, brand impersonation...) |
| Payment QR codes (start with `000201`, EMVCo) | **AI model** | Random Forest trained by our team on 16 payload features |

> ⚠️ Results are an automated estimate, not a guarantee of safety. See [Limitations](#limitations).

---

## Features

- **Three ways to scan:** camera snapshot, image upload (PNG, JPG, WebP, BMP) or pasted link/text
- **Clear verdict:** Valid / Suspicious / Scam, a 0–100 risk score and a "What to do" recommendation
- **Explained results:** every check is listed with the reason (failed and warning checks first, passed checks collapsed)
- **Live counters and history** of the current session, plus a downloadable text report
- **Model Performance page:** results from our training notebook, stress tests, figures and a live test you can run
- **How it works page:** plain-language explanation of what is checked
- **Safe by design:** links are never opened automatically, images are processed in memory and never stored
- **Plain HTML version** in `website/` that needs no Python

## Quick start

**Requirements:** Python **3.12 or 3.13** is recommended (the model was trained with scikit-learn 1.6.1). Python 3.14 also works: `requirements.txt` then installs a newer prebuilt scikit-learn, which loads the model with a harmless version warning.

### Windows (easiest)
1. Install Python 3.12 from python.org and tick **"Add python.exe to PATH"**.
2. Double-click **`run_app.bat`**. It creates a virtual environment, installs the packages and starts the app.

### Manual
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open **http://localhost:8501**. Keep the terminal open while you use the app and stop it with `Ctrl + C`.

> Run every command from the folder that contains `app.py`. The camera tab needs `localhost` or HTTPS.

## Using the app

1. **Scan a code** with the Camera, Upload or Paste tab, or click one of the three examples (normal payment, tampered payment, fake PayPal link).
2. **Read the report:** verdict, risk score, what to do, and why. Open *Technical details* to see the decoded text.
3. Use the sidebar to review recent scans or clear them. The green **"AI model active"** box confirms the model is loaded.

### Score bands
| Score | Verdict |
|---|---|
| 0–19 | ✅ Valid |
| 20–49 | ⚠️ Suspicious |
| 50–100 | ⛔ Scam |

For payment codes the score is the model's probability × 100. A payment code in a structure the model does not know is shown as *could not be assessed* (Suspicious), **never** as Valid. A wrong checksum also downgrades a "benign" result to Suspicious.

## The AI model

| | |
|---|---|
| Algorithm | Random Forest, 16 features (lengths, digit patterns, URL/`DEAD` markers, provider name) |
| Training data | 100,000 synthetic QR payloads (50,000 original + 50,000 augmented), 80,000 train / 20,000 test |
| Held-out test | Precision 98.8% · Recall 99.96% · F1 99.4% (121 false alarms, 4 missed attacks out of 20,000) |
| Files | `models/qr_scanner_model_v1.0.0.joblib`, `models/qr_scanner.py`, `models/model_card.md` |

Full numbers, charts and stress tests are on the **Model Performance** page and in `qrshield/model_results.py`.

## Limitations

- The training data is **synthetic**. The tampering in it leaves artificial markers (a URL, the text "DEAD", runs of repeated digits), and the model learns them. Without those markers, accuracy drops sharply (see the Reality check tab).
- A stealthy attack, such as **swapping only the account number**, can read as Valid. Two such codes are in the bundled test set and are missed on purpose.
- Payment providers the model has not seen can give unreliable results.
- Shortened links and trusted sites cannot be followed: a bad page on a trusted domain is not detected.
- The app reads the decoded text only. It cannot judge the printed code, the shop or the sender.

## Testing

Run from the folder that contains `app.py`, with the virtual environment active.

| Command | What it does |
|---|---|
| `python -m tests.run_tests` | Runs the 19 bundled QR images (6 normal, 13 malicious): **17 / 19 correct** |
| `python -m tests.batch_images "C:\path\to\images" 100` | Tests a folder of dataset images. Labels come from the file names `BQR_BEN_*` / `BQR_MAL_*` |
| `python -m tests.diagnose "C:\path\to\image.png"` | Shows exactly what is decoded and decided for one image (versions, CRC, features, model score) |

## Project structure

```
TrustScan/
├── app.py                      Scanner page (entry point)
├── pages/
│   ├── 2_Model_Performance.py  results, reality check, figures, live test
│   └── 3_How_it_works.py       plain-language explanation
├── ui/                         interface only
│   ├── styles.py               theme, CSS, panel helpers
│   ├── components.py           cards, report, tables, sidebar
│   └── state.py                session state and the scan entry point
├── qrshield/                   core logic, no UI code
│   ├── rules.py                rule-based checks for links and other codes
│   ├── decoder.py              reads text from a QR image (OpenCV, checksum-checked)
│   ├── payment_model.py        bridge to the AI model
│   ├── service.py              routes a decoded value to the right analyser
│   ├── model_results.py        numbers copied from the training notebook
│   └── evaluation.py           runs the bundled test set
├── models/                     the team's trained model, scanner code and model card
├── assets/figures/             charts exported from the notebook
├── tests/                      run_tests.py, batch_images.py, diagnose.py, test_set/
├── website/                    plain HTML/CSS/JS version (open trustscan-single.html)
├── .streamlit/config.toml      dark theme and server settings
├── requirements.txt
├── run_app.bat                 one-click start for Windows
└── .gitignore
```

## Deploying on Streamlit Community Cloud

1. Push the project to a GitHub repository. Include the hidden `.streamlit` folder, and keep `.venv` out (the `.gitignore` already does this).
2. At https://share.streamlit.io choose **Create app**, pick the repository and branch, and set the main file to `app.py`. If the project sits in a subfolder of the repository, use that path, for example `TrustScan/app.py`.
3. Under **Advanced settings** select **Python 3.12**.
4. Deploy. To update later, commit and push; the app redeploys on its own. If the page looks old, use **Reboot app** in the app menu and refresh with `Ctrl + F5`.

## Troubleshooting

| Problem | Fix |
|---|---|
| `File does not exist: app.py` | You are in the wrong folder. Go into the folder that contains `app.py`. |
| `pip` / `streamlit` not recognized | Use `python -m pip ...` and `python -m streamlit ...`. |
| scikit-learn tries to build and fails | Use Python 3.12/3.13, or Python 3.14 with the current `requirements.txt`. |
| Sidebar shows "AI model not loaded" | Run `python -m pip install -r requirements.txt`, restart the app, and read the error under *Details*. |
| `Application Control policy has blocked this file` | Windows is blocking a compiled package (common on school or work PCs). The app already works without pandas. If another package is blocked, deploy online or use another computer. |
| Camera does not start | Allow camera access in the browser and use `localhost` or HTTPS. Upload an image instead. |
| Benign dataset code reads Suspicious | Run `python -m tests.diagnose "<image path>"` and check `Model loaded` and the CRC line. |

## Credits

- Dataset: BanglaQR-Quish (original images and payloads), extended with 50,000 augmented rows by our team
- Built with Streamlit, OpenCV, scikit-learn and NumPy
- Authors: _add your team's names here_
