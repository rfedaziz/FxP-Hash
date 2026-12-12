"""Compare a fresh run of experiments.py with the results published in results/.

Usage:
    python experiments.py --out results_check            # or --only E1 E2 E3 ... for a subset
    python verify_results.py results_check               # compares every table that was produced
"""
import glob
import os
import sys

import pandas as pd

REF = "results"
TABLES = {
    "E1_avalanche_rounds.csv": "Table 3 / Figure 3 (avalanche per round)",
    "E2_avalanche_position_length.csv": "Table 4 (position and length)",
    "E3_sac.csv": "Table 5 (SAC)",
    "E4_bic.csv": "Table 5, last row (BIC)",
    "E3_stability_reference.csv": "Table 6 (stability rate)",
    "E5a_ml_main.csv": "Table 8 (ML regression)",
    "E5a_permutation.csv": "Section 6.4 (permutation test)",
    "E5b_fxp_all_bits.csv": "Section 6.4 (all output bits)",
    "E5c_controls_rounds.csv": "Table 9 (positive controls)",
    "E6_distinguisher.csv": "Table 10 (distinguisher)",
    "E7_nist_sanity.csv": "Section 6.3 (monobit and runs)",
    "E8_throughput.csv": "Table 11 (throughput, machine-dependent)",
    "E9_before_after.csv": "Section 6.2 (before/after)",
}
TOL = 1e-3          # allowed absolute difference (library versions can change the 4th decimal of ML scores)


def main(new_dir):
    ok_all = True
    for path in sorted(glob.glob(os.path.join(new_dir, "*.csv"))):
        name = os.path.basename(path)
        if name not in TABLES:
            continue
        a, b = pd.read_csv(os.path.join(REF, name)), pd.read_csv(path)
        if name == "E8_throughput.csv":
            print(f"[info ] {TABLES[name]}: depends on the machine, compare ratios only")
            continue
        num = a.select_dtypes("number").columns
        same_shape = a.shape == b.shape
        diff = float((a[num] - b[num]).abs().max().max()) if same_shape and len(num) else float("nan")
        text_same = same_shape and all((a[c].astype(str) == b[c].astype(str)).all() for c in a.columns if c not in num)
        ok = same_shape and text_same and diff <= TOL
        ok_all &= ok
        print(f"[{'MATCH' if ok else 'DIFF '}] {TABLES[name]:45s} max abs difference = {diff:.2e}")
    print("\nAll produced tables match the published results." if ok_all else "\nSome tables differ, see above.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results_check")
