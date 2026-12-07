"""Command-line test run.  From the project folder:  python -m tests.run_tests"""
from qrshield.evaluation import run_test_set
from qrshield.payment_model import load_scanner

scanner, err = load_scanner()
if scanner is None:
    print("Model not loaded:", err)
rows = run_test_set(scanner)
for r in rows:
    print(f"{r['#']:>2}  {r['Expected']:<9} {r['Result']:<10} {str(r['Score']):>5}  {'yes' if r['Correct'] else 'NO '}  {r['Category']}")
ok = sum(r["Correct"] for r in rows)
print(f"\nCorrect: {ok}/{len(rows)} ({ok / len(rows):.0%})  [Suspicious or Scam counts as flagged]")
