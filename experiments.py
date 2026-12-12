"""
FxP-Hash v2 - complete experimental suite for the revised manuscript (IJIES 20267088).

Usage:
    python experiments.py --quick                 # smoke test, a few minutes
    python experiments.py                         # full run (paper numbers)
    python experiments.py --only E3 E5            # selected experiments

Experiments (reviewer comment answered in brackets):
  E1  Avalanche per round, 1-/2-bit flips, with ablations           [R1-7, R2-2]
  E2  Avalanche by input position and message length                [R2-5]
  E3  Full SAC matrix + avalanche-stability rate vs ideal            [R1-6, R2-5]
  E4  Bit Independence Criterion (BIC)                               [R2-5]
  E5  ML regression benchmark: positive/negative controls, baselines,
      grouped CV, permutation test, bootstrap CIs, all 128 bits      [R1-4,5,8, R2-1,3,4]
  E6  Gohr-style neural/tree distinguisher (real vs random), rounds  [R2-1, R1-12]
  E7  NIST SP 800-22 input file + monobit/runs sanity tests          [statistical randomness]
  E8  Same-language throughput benchmark                             [R1-9]
  E9  Before/after: v1 design vs v2 on the weak input positions      [R2-2]
All outputs (CSV, PNG, summary.md, environment.json) go to ./results/.
"""
import argparse
import hashlib
import json
import math
import os
import platform
import sys
import time

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from scipy import stats  # noqa: E402
from sklearn.dummy import DummyRegressor  # noqa: E402
from sklearn.ensemble import RandomForestRegressor  # noqa: E402
from sklearn.metrics import (mean_absolute_error, mean_squared_error,  # noqa: E402
                             r2_score, roc_auc_score, accuracy_score)
from sklearn.model_selection import GroupKFold, cross_val_score  # noqa: E402
from sklearn.neural_network import MLPRegressor  # noqa: E402
from xgboost import XGBClassifier, XGBRegressor  # noqa: E402

import fxp_hash as FX  # noqa: E402
from baselines import (linear_hash128, md5_128, md5_py, self_test,  # noqa: E402
                       sha256_128, sha256_py)

SEED = 20261209
MSG_LEN = 55            # longest single-block message: all 440 message bits in one compression
R_FULL = FX.DEFAULT_ROUNDS
OUT = "results"
SUMMARY: list[str] = []

# chart colours (validated categorical slots 1-3; diverging blue <-> grey <-> red)
C_BLUE, C_ORANGE, C_AQUA = "#257de0", "#f47230", "#00b894"
C_RED, C_GREY = "#ec4647", "#efefef"

CFG = {
    "full": dict(aval_msgs=5000, pos_msgs=2000, sac_msgs=1000, ml_msgs=10000, ml_per=10,
                 perm=30, boot=300, dist_n=50000, nist_seqs=100, tp_reps=5,
                 tp_sizes=[64, 1024, 65536, 1048576], xgb_bits=list(range(0, 128, 8))),
    "quick": dict(aval_msgs=400, pos_msgs=300, sac_msgs=60, ml_msgs=1500, ml_per=10,
                  perm=5, boot=100, dist_n=6000, nist_seqs=4, tp_reps=2,
                  tp_sizes=[64, 1024, 65536], xgb_bits=[0, 64]),
}


# ============================================================ helpers
def log(s=""):
    print(s, flush=True)


def section(title):
    log("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)
    SUMMARY.append(f"\n## {title}\n")


def table_out(df: pd.DataFrame, name: str, note: str = ""):
    path = os.path.join(OUT, f"{name}.csv")
    df.to_csv(path, index=False)
    log(df.to_string(index=False))
    md = df.copy()
    md.columns = [str(c).replace("|", "") for c in md.columns]
    for c in md.columns:
        if pd.api.types.is_integer_dtype(md[c]):
            md[c] = md[c].astype(str)
    SUMMARY.append(md.to_markdown(index=False, floatfmt=".4f") if _has_tabulate() else md.to_string(index=False))
    if note:
        SUMMARY.append(f"\n{note}\n")


def _has_tabulate():
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


def bits16(d: bytes) -> np.ndarray:
    return np.unpackbits(np.frombuffer(d[:16], dtype=np.uint8))


def hd(a: bytes, b: bytes) -> int:
    return sum((x ^ y).bit_count() for x, y in zip(a, b))


def flip(msg: bytes, positions) -> bytes:
    m = bytearray(msg)
    for p in positions:
        m[p // 8] ^= 0x80 >> (p % 8)        # bit 0 = MSB of byte 0
    return bytes(m)


def fxp(rounds=R_FULL, diffusion=True, schedule="v2", perturb=True):
    return lambda m: FX.fxp_hash(m, rounds=rounds, use_diffusion=diffusion,
                                 schedule=schedule, perturb=perturb)


V1_LEGACY = fxp(8, True, "v1", False)       # the submitted design


def ideal_stability(nbits: int) -> float:
    lo, hi = 0.45 * nbits, 0.55 * nbits
    return sum(math.comb(nbits, k) for k in range(nbits + 1) if lo <= k <= hi) / 2 ** nbits


# ============================================================ E1
def e1_avalanche_rounds(cfg):
    section("E1 - Avalanche per round (55-byte single-block messages)")
    rng = np.random.default_rng(SEED + 1)
    msgs = [rng.bytes(MSG_LEN) for _ in range(cfg["aval_msgs"])]
    nb = MSG_LEN * 8
    variants = {
        "v2 (proposed)": dict(diffusion=True, schedule="v2", perturb=True),
        "v2 without diffusion layer": dict(diffusion=False, schedule="v2", perturb=True),
        "v1 (submitted design)": dict(diffusion=True, schedule="v1", perturb=False),
    }
    rows = []
    for R in range(1, R_FULL + 1):
        row = {"Round": R}
        for name, kw in variants.items():
            h = fxp(R, **kw)
            for k in (1, 2):
                if k == 2 and name != "v2 (proposed)":
                    continue
                d = np.array([hd(h(m), h(flip(m, rng.choice(nb, k, replace=False)))) for m in msgs]) / 1.28
                tag = f"{name} {k}-bit"
                row[f"{tag} mean%"] = d.mean()
                row[f"{tag} sd"] = d.std()
                row[f"{tag} min%"] = d.min()
        rows.append(row)
        log(f"  round {R} done")
    df = pd.DataFrame(rows)
    table_out(df, "E1_avalanche_rounds",
              "Ideal: mean 50%, sd = 100*sqrt(0.25/128) = 4.42%. 'min%' is the worst case observed.")

    plot_e1(df)


def plot_e1(df):
    fig, ax = plt.subplots(figsize=(6.4, 3.8), dpi=200)
    series = [("v2 (proposed) 1-bit mean%", "FxP-Hash v2", C_BLUE, "o"),
              ("v1 (submitted design) 1-bit mean%", "v1 (submitted)", C_AQUA, "^"),
              ("v2 without diffusion layer 1-bit mean%", "v2, no diffusion layer", C_ORANGE, "s")]
    for col, label, c, mk in series:
        ax.plot(df["Round"], df[col], color=c, lw=2, marker=mk, ms=6, label=label)
    ax.axhline(50, color="#9c9c9c", lw=1, ls="--")
    ax.text(1, 51.5, "ideal 50%", va="bottom", fontsize=8, color="#555555")
    ax.set_xlabel("Number of rounds")
    ax.set_ylabel("Mean output bits changed (%)")
    ax.set_xticks(range(1, int(df["Round"].max()) + 1))
    ax.set_ylim(0, 60)
    ax.grid(axis="y", color="#e5e5e5", lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="center right", bbox_to_anchor=(1.0, 0.42))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_E1_avalanche_rounds.png"))
    plt.close(fig)


# ============================================================ E2
def e2_position_length(cfg):
    section("E2 - Avalanche by input position and message length (full rounds)")
    rng = np.random.default_rng(SEED + 2)
    rows = []
    for L in (16, 55, 64, 200):
        msgs = [rng.bytes(L) for _ in range(cfg["pos_msgs"])]
        edges = np.linspace(0, L, 9).astype(int)          # 8 position buckets
        for name, h in (("v2 R=%d" % R_FULL, fxp()), ("v1 R=8", V1_LEGACY)):
            for a, b in zip(edges[:-1], edges[1:]):
                d = np.array([hd(h(m), h(flip(m, [rng.integers(a * 8, b * 8)]))) for m in msgs])
                rows.append({"Message bytes": L, "Design": name, "Flipped bytes": f"{a}-{b - 1}",
                             "Mean %": d.mean() / 1.28, "SD %": d.std() / 1.28, "Min bits": int(d.min())})
        log(f"  length {L} done")
    table_out(pd.DataFrame(rows), "E2_avalanche_position_length")


# ============================================================ E3 + E4
def e3_sac_bic(cfg):
    section("E3 - Strict Avalanche Criterion (440 input bits x 128 output bits)  +  E4 - BIC")
    rng = np.random.default_rng(SEED + 3)
    n, nb = cfg["sac_msgs"], MSG_LEN * 8
    h = fxp()
    counts = np.zeros((nb, 128))
    S = np.zeros(128)
    C = np.zeros((128, 128))
    N = 0
    weights = []
    for t in range(n):
        m = rng.bytes(MSG_LEN)
        hb = bits16(h(m))
        D = np.empty((nb, 128), dtype=np.float64)
        for i in range(nb):
            D[i] = hb ^ bits16(h(flip(m, [i])))
        counts += D
        S += D.sum(0)
        C += D.T @ D
        N += nb
        weights.extend(D.sum(1).tolist())
        if (t + 1) % max(1, n // 10) == 0:
            log(f"  {t + 1}/{n} messages")
    P = counts / n
    se = math.sqrt(0.25 / n)
    z = (P - 0.5) / se
    chi2 = float((z ** 2).sum())
    dof = P.size
    p_chi = float(stats.chi2.sf(chi2, dof))
    sim = np.abs(rng.binomial(n, 0.5, size=(20, nb, 128)) / n - 0.5).max(axis=(1, 2))
    w = np.array(weights)
    stab = float(np.mean((w >= 0.45 * 128) & (w <= 0.55 * 128)))
    df = pd.DataFrame([{
        "Messages": n, "Perturbations": N,
        "Mean flip probability": P.mean(), "SD of matrix": P.std(),
        "Ideal SD (sampling)": se,
        "Entries outside 95% band (%)": float(np.mean(np.abs(z) > 1.96) * 100),
        "Max abs(P-0.5)": float(np.abs(P - 0.5).max()),
        "Expected max abs(P-0.5) (ideal, simulated)": float(sim.mean()),
        "Chi-square": chi2, "dof": dof, "p-value": p_chi,
        "Avalanche stability [45%,55%] (%)": stab * 100,
        "Ideal stability, 128-bit (%)": ideal_stability(128) * 100,
    }])
    t3 = df.T.reset_index().rename(columns={"index": "Quantity", 0: "Value"})
    t3["Value"] = [f"{v:.0f}" if float(v).is_integer() and abs(v) > 1 else f"{v:.4f}" for v in t3["Value"]]
    table_out(t3, "E3_sac",
              "Ideal: ~5% of entries outside the 95% band; chi-square p-value not small; "
              "stability close to the binomial ideal.")
    np.save(os.path.join(OUT, "E3_sac_matrix.npy"), P)

    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=200)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("div", [C_BLUE, C_GREY, C_RED])
    lim = max(0.05, float(np.abs(P - 0.5).max()))
    im = ax.imshow(P.T, aspect="auto", cmap=cmap, vmin=0.5 - lim, vmax=0.5 + lim, interpolation="nearest")
    ax.set_xlabel("Input bit flipped (0-439)")
    ax.set_ylabel("Output bit (0-127)")
    cb = fig.colorbar(im, ax=ax, fraction=0.04)
    cb.set_label("Flip probability")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_E3_sac_heatmap.png"))
    plt.close(fig)

    # stability rate of reference hashes under the same protocol
    ref = {"MD5 (128)": hashlib.md5, "SHA-1 (160)": hashlib.sha1, "SHA-256 (256)": hashlib.sha256}
    rows = [{"Algorithm": "FxP-Hash v2 (128)", "Measured (%)": stab * 100,
             "Ideal (%)": ideal_stability(128) * 100}]
    for name, fn in ref.items():
        ws, nbits = [], fn().digest_size * 8
        for _ in range(n * 20):
            m = rng.bytes(MSG_LEN)
            a = fn(m).digest()
            ws.append(hd(a, fn(flip(m, [rng.integers(nb)])).digest()) / nbits)
        ws = np.array(ws)
        rows.append({"Algorithm": name, "Measured (%)": float(np.mean((ws >= .45) & (ws <= .55)) * 100),
                     "Ideal (%)": ideal_stability(nbits) * 100})
    table_out(pd.DataFrame(rows), "E3_stability_reference",
              "The stability rate depends on digest length; ~98% is impossible for an ideal 128/160/256-bit hash.")

    # ---- E4 BIC from accumulated moments
    mu = S / N
    cov = C / N - np.outer(mu, mu)
    sd = np.sqrt(np.diag(cov))
    R = cov / np.outer(sd, sd)
    off = np.abs(R[np.triu_indices(128, 1)])
    npairs = off.size
    exp_max = math.sqrt(2 * math.log(2 * npairs)) / math.sqrt(N)
    df4 = pd.DataFrame([{"Output-bit pairs": npairs, "Samples": N,
                         "Mean abs(r)": off.mean(), "Max abs(r)": off.max(),
                         "Approx. expected max abs(r) (independent bits)": exp_max,
                         "Pairs with abs(r) > 3/sqrt(N) (%)": float(np.mean(off > 3 / math.sqrt(N)) * 100)}])
    SUMMARY.append("\n### E4 - Bit Independence Criterion\n")
    table_out(df4, "E4_bic", "Note: samples from the same base message are not fully independent; "
                             "treat the expected maximum as approximate.")


# ============================================================ E5 ML regression
def make_dataset(h, nmsg, per, seed, lo=0, hi=MSG_LEN):
    """X = input-difference bits within bytes [lo,hi), Y = 128 output-difference bits, groups = base message."""
    rng = np.random.default_rng(seed)
    nb = (hi - lo) * 8
    n = nmsg * per
    X = np.zeros((n, nb), dtype=np.float32)
    Y = np.zeros((n, 128), dtype=np.uint8)
    G = np.repeat(np.arange(nmsg), per)
    k = 0
    for _ in range(nmsg):
        m = rng.bytes(MSG_LEN)
        hb = bits16(h(m))
        for j in range(per):
            pos = rng.choice(nb, 1 if j < per // 2 else 2, replace=False)
            X[k, pos] = 1
            Y[k] = hb ^ bits16(h(flip(m, [lo * 8 + p for p in pos])))
            k += 1
    return X, Y, G


def split(G):
    cut = int(G.max() * 0.8)
    tr = G < cut
    return tr, ~tr


def xgb_reg(n=200):
    return XGBRegressor(n_estimators=n, max_depth=6, learning_rate=0.05, tree_method="hist",
                        random_state=SEED, n_jobs=2, verbosity=0)


def models():
    return {
        "Mean baseline (Dummy)": DummyRegressor(strategy="mean"),
        "Random Forest": RandomForestRegressor(n_estimators=100, max_depth=12, min_samples_leaf=5,
                                               random_state=SEED, n_jobs=2),
        "XGBoost": xgb_reg(),
        "MLP": MLPRegressor(hidden_layer_sizes=(128, 64), alpha=1e-3, learning_rate_init=1e-3,
                            max_iter=60, early_stopping=True, n_iter_no_change=5, random_state=SEED),
    }


def boot_ci(y, p, B, rng):
    n = len(y)
    idx = rng.integers(0, n, size=(B, n))
    yb, pb = y[idx], p[idx]
    ss_res = ((yb - pb) ** 2).sum(1)
    ss_tot = ((yb - yb.mean(1, keepdims=True)) ** 2).sum(1)
    r = 1 - ss_res / np.where(ss_tot == 0, 1, ss_tot)
    return float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def e5_ml(cfg):
    section("E5 - ML regression benchmark (target: output-difference bits; features: input-difference bits)")
    rng = np.random.default_rng(SEED + 5)
    nm, per = cfg["ml_msgs"], cfg["ml_per"]
    SUMMARY.append(f"Dataset per hash: {nm} base messages x {per} perturbations = {nm * per} samples "
                   f"(half 1-bit, half 2-bit flips). Split by base message: 80% train / 20% test; "
                   f"5-fold GroupKFold CV inside the training set. R^2 on a 0/1 target equals the Brier skill score.\n")

    # ---- E5a main table: three hashes x four models, target output bit 0
    hashes = {"FxP-Hash v2 (R=%d)" % R_FULL: fxp(), "MD5 (first 128 bits)": md5_128,
              "SHA-256 (first 128 bits)": sha256_128}
    rows, perm_rows = [], []
    for hname, h in hashes.items():
        log(f"  building dataset: {hname}")
        X, Y, G = make_dataset(h, nm, per, SEED + 50)
        tr, te = split(G)
        y = Y[:, 0].astype(np.float32)
        for mname, model in models().items():
            cv = cross_val_score(model, X[tr], y[tr], groups=G[tr], cv=GroupKFold(5),
                                 scoring="r2", n_jobs=1, error_score="raise")
            model.fit(X[tr], y[tr])
            p = model.predict(X[te])
            lo_, hi_ = boot_ci(y[te], p, cfg["boot"], rng)
            rows.append({"Hash": hname, "Model": mname, "CV R2 mean": cv.mean(), "CV R2 sd": cv.std(),
                         "Test R2": r2_score(y[te], p), "95% CI low": lo_, "95% CI high": hi_,
                         "Test MSE": mean_squared_error(y[te], p), "Test MAE": mean_absolute_error(y[te], p)})
            log(f"    {mname}: test R2 {rows[-1]['Test R2']:.4f}")
        # permutation test (XGBoost)
        obs = r2_score(y[te], xgb_reg().fit(X[tr], y[tr]).predict(X[te]))
        null = []
        for _ in range(cfg["perm"]):
            null.append(r2_score(y[te], xgb_reg().fit(X[tr], rng.permutation(y[tr])).predict(X[te])))
        null = np.array(null)
        perm_rows.append({"Hash": hname, "XGBoost test R2": obs, "Null mean": null.mean(), "Null max": null.max(),
                          "Permutations": len(null),
                          "p-value": (1 + np.sum(null >= obs)) / (1 + len(null))})
        # all-bit summaries
        if hname.startswith("FxP"):
            bit_r2 = []
            for b in cfg["xgb_bits"]:
                yb = Y[:, b].astype(np.float32)
                bit_r2.append(r2_score(yb[te], xgb_reg(100).fit(X[tr], yb[tr]).predict(X[te])))
            mlp = MLPRegressor(hidden_layer_sizes=(256, 128), alpha=1e-3, max_iter=60, early_stopping=True,
                               random_state=SEED).fit(X[tr], Y[tr].astype(np.float32))
            pm = mlp.predict(X[te])
            mlp_r2 = [r2_score(Y[te, b], pm[:, b]) for b in range(128)]
            fxp_bits = pd.DataFrame([
                {"Model": f"XGBoost, {len(bit_r2)} output bits", "Mean R2": np.mean(bit_r2),
                 "Max R2": np.max(bit_r2), "Min R2": np.min(bit_r2)},
                {"Model": "MLP multi-output, all 128 bits", "Mean R2": np.mean(mlp_r2),
                 "Max R2": np.max(mlp_r2), "Min R2": np.min(mlp_r2)}])
        del X, Y
    table_out(pd.DataFrame(rows), "E5a_ml_main",
              "A hash is ML-distinguishable only if Test R2 is significantly > 0 (CI low > 0, permutation p small).")
    SUMMARY.append("\n### E5a - permutation test (XGBoost, output bit 0)\n")
    table_out(pd.DataFrame(perm_rows), "E5a_permutation")
    SUMMARY.append("\n### E5b - FxP-Hash v2, all output bits\n")
    table_out(fxp_bits, "E5b_fxp_all_bits")

    # ---- E5c sensitivity: positive controls and reduced rounds (XGBoost, 8 output bits)
    SUMMARY.append("\n### E5c - Sensitivity of the benchmark: positive controls and reduced rounds\n")
    ctrl = {"Linear control (4x CRC-32)": (linear_hash128, 0, MSG_LEN)}
    for R in (1, 2, 3, 4, 5, 6, 7, 8, 10, R_FULL):
        ctrl[f"FxP-Hash v2, R={R}"] = (fxp(R), 0, MSG_LEN)
    ctrl[f"FxP-Hash v2 without diffusion layer, R={R_FULL}"] = (fxp(R_FULL, diffusion=False), 0, MSG_LEN)
    ctrl["v1 submitted design (R=8), all bytes"] = (V1_LEGACY, 0, MSG_LEN)
    ctrl["v1 submitted design (R=8), bytes 48-54"] = (V1_LEGACY, 48, MSG_LEN)
    ctrl[f"FxP-Hash v2 (R={R_FULL}), bytes 48-54"] = (fxp(), 48, MSG_LEN)
    bits = list(range(0, 128, 16))
    z = stats.norm.ppf(1 - 0.025 / len(bits))           # Bonferroni over the bits tested
    rows = []
    for name, (h, lo, hi) in ctrl.items():
        X, Y, G = make_dataset(h, nm, per, SEED + 51, lo, hi)
        tr, te = split(G)
        r2s, lows = [], []
        for b in bits:
            yb = Y[:, b].astype(np.float32)
            p = xgb_reg(100).fit(X[tr], yb[tr]).predict(X[te])
            r2s.append(r2_score(yb[te], p))
            # bootstrap SE -> Bonferroni-corrected lower bound
            idx = rng.integers(0, te.sum(), size=(cfg["boot"], te.sum()))
            yt, pt = yb[te][idx], p[idx]
            rb = 1 - ((yt - pt) ** 2).sum(1) / ((yt - yt.mean(1, keepdims=True)) ** 2).sum(1).clip(1e-12)
            lows.append(r2s[-1] - z * rb.std())
        rows.append({"Construction": name, "Mean test R2": np.mean(r2s), "Max test R2": np.max(r2s),
                     "Bits with significant R2 > 0": f"{sum(l > 0 for l in lows)}/{len(bits)}",
                     "Distinguishable": "YES" if any(l > 0 for l in lows) else "no"})
        log(f"    {name}: mean R2 {rows[-1]['Mean test R2']:.4f}  -> {rows[-1]['Distinguishable']}")
    table_out(pd.DataFrame(rows), "E5c_controls_rounds",
              "Significance: bootstrap lower bound with Bonferroni correction over the tested output bits. "
              "Note: tree regressors fit sparse dependencies well but dense GF(2)-linear (parity) "
              "dependencies poorly, which is why the linear control has a small R2 here; E6 detects it fully.")


# ============================================================ E6 distinguisher
def e6_distinguisher(cfg):
    section("E6 - Real-vs-random distinguisher (Gohr-style), XGBoost classifier")
    rng = np.random.default_rng(SEED + 6)
    n = cfg["dist_n"]
    deltas = {"bit 0 (byte 0)": 0, "bit 432 (byte 54)": 432}
    rows = []
    cases = [("Linear control (4x CRC-32)", dname, pos, linear_hash128) for dname, pos in deltas.items()]
    for dname, pos in deltas.items():
        for R in (1, 2, 3, 4, 5, 6, 7, 8, 10, R_FULL):
            cases.append((f"FxP-Hash v2, R={R}", dname, pos, fxp(R)))
    for cname, dname, pos, h in cases:
        if True:
            X = np.zeros((2 * n, 256), dtype=np.float32)
            yl = np.zeros(2 * n, dtype=np.int8)
            for k in range(n):
                m = rng.bytes(MSG_LEN)
                a = bits16(h(m))
                X[k, :128] = a
                X[k, 128:] = bits16(h(flip(m, [pos])))
                yl[k] = 1
                X[n + k, :128] = bits16(h(rng.bytes(MSG_LEN)))
                X[n + k, 128:] = np.unpackbits(np.frombuffer(rng.bytes(16), dtype=np.uint8))
            perm = rng.permutation(2 * n)
            X, yl = X[perm], yl[perm]
            cut = int(0.8 * 2 * n)
            clf = XGBClassifier(n_estimators=200, max_depth=6, learning_rate=0.1, tree_method="hist",
                                random_state=SEED, n_jobs=2, verbosity=0)
            clf.fit(X[:cut], yl[:cut])
            pr = clf.predict_proba(X[cut:])[:, 1]
            acc = accuracy_score(yl[cut:], pr > 0.5)
            nt = len(pr)
            p_binom = float(stats.binomtest(int(round(acc * nt)), nt, 0.5, alternative="greater").pvalue)
            rows.append({"Construction": cname, "Input difference": dname, "Test accuracy": acc,
                         "95% CI half-width": 1.96 * math.sqrt(0.25 / nt),
                         "AUC": roc_auc_score(yl[cut:], pr), "p-value (acc > 0.5)": p_binom,
                         "Distinguishable": "YES" if p_binom < 0.001 else "no"})
            log(f"    {cname}, {dname}: acc {acc:.4f}")
    table_out(pd.DataFrame(rows), "E6_distinguisher",
              "Pairs (H(m), H(m xor delta)) vs (H(m), random). Accuracy 0.5 = no distinguisher; "
              "'YES' = binomial p < 0.001. Words W24-W31 are first injected in round 3, so a difference "
              "in byte 54 passes through R-3 rounds.")


# ============================================================ E7 NIST
def e7_nist(cfg):
    section("E7 - NIST SP 800-22 input + built-in sanity tests")
    seq_bits = 1_000_000
    per_seq = math.ceil(seq_bits / 128)
    h = fxp()
    path = os.path.join(OUT, "nist_fxp_v2_counter_mode.bin")
    mono_p, runs_p = [], []
    ctr = 0
    with open(path, "wb") as f:
        for s in range(cfg["nist_seqs"]):
            buf = bytearray()
            for _ in range(per_seq):
                buf += h(ctr.to_bytes(8, "big"))
                ctr += 1
            f.write(buf[: seq_bits // 8])
            b = np.unpackbits(np.frombuffer(bytes(buf[: seq_bits // 8]), dtype=np.uint8)).astype(np.int8)
            nbits = len(b)
            s_obs = abs((2 * b - 1).sum()) / math.sqrt(nbits)
            mono_p.append(math.erfc(s_obs / math.sqrt(2)))
            pi = b.mean()
            v = 1 + int(np.sum(b[1:] != b[:-1]))
            runs_p.append(math.erfc(abs(v - 2 * nbits * pi * (1 - pi)) /
                                    (2 * math.sqrt(2 * nbits) * pi * (1 - pi))))
            log(f"  sequence {s + 1}/{cfg['nist_seqs']}")
    df = pd.DataFrame([
        {"Test": "Frequency (monobit)", "Sequences": len(mono_p),
         "Pass rate (p >= 0.01)": np.mean(np.array(mono_p) >= 0.01),
         "Uniformity p-value": stats.kstest(mono_p, "uniform").pvalue},
        {"Test": "Runs", "Sequences": len(runs_p),
         "Pass rate (p >= 0.01)": np.mean(np.array(runs_p) >= 0.01),
         "Uniformity p-value": stats.kstest(runs_p, "uniform").pvalue}])
    table_out(df, "E7_nist_sanity",
              f"Full suite: run the official NIST STS (assess 1000000) on {path} "
              f"({cfg['nist_seqs']} sequences x 10^6 bits, binary format). "
              f"Input i is the 8-byte big-endian counter i.")


# ============================================================ E8 throughput
def e8_throughput(cfg):
    section("E8 - Throughput (same language: pure Python; C/OpenSSL shown for reference only)")
    py = {f"FxP-Hash v2 (R={R_FULL})": fxp(), "FxP-Hash v1 (R=8, submitted)": V1_LEGACY,
          "SHA-256 (pure Python)": sha256_py, "MD5 (pure Python)": md5_py}
    c_ref = {"SHA-256 (hashlib/C)": lambda d: hashlib.sha256(d).digest(),
             "MD5 (hashlib/C)": lambda d: hashlib.md5(d).digest(),
             "BLAKE2s (hashlib/C)": lambda d: hashlib.blake2s(d).digest()}
    rng = np.random.default_rng(SEED + 8)
    rows = []
    for size in cfg["tp_sizes"]:
        data = rng.bytes(size)
        reps_small = max(1, 20000 // max(size, 1))
        for group, fns in (("Pure Python", py), ("C reference", c_ref)):
            for name, fn in fns.items():
                times = []
                for _ in range(cfg["tp_reps"]):
                    t = time.perf_counter()
                    for _ in range(reps_small):
                        fn(data)
                    times.append((time.perf_counter() - t) / reps_small)
                med = float(np.median(times))
                rows.append({"Message size (bytes)": size, "Group": group, "Algorithm": name,
                             "Median time (ms)": med * 1e3, "Throughput (Mbit/s)": size * 8 / med / 1e6})
        log(f"  size {size} done")
    df = pd.DataFrame(rows)
    table_out(df, "E8_throughput",
              f"Operation count, FxP-Hash v2: {R_FULL} rounds x (8 additions + 8 rotations + 16 XOR + 16 XOR "
              f"diffusion) + 8 feed-forward XOR = {R_FULL * 48 + 8} word operations per 64-byte block "
              f"({(R_FULL * 48 + 8) / 64:.1f} 16-bit operations per byte).")


# ============================================================ E9
def e9_before_after(cfg):
    section("E9 - Before/after: submitted v1 design vs v2 on the weak input positions (bytes 48-54)")
    rng = np.random.default_rng(SEED + 9)
    msgs = [rng.bytes(MSG_LEN) for _ in range(cfg["pos_msgs"])]
    rows = []
    for name, h in (("v1 (R=8, submitted)", V1_LEGACY), (f"v2 (R={R_FULL}, proposed)", fxp())):
        for a, b in ((0, 8), (48, 55)):
            d = np.array([hd(h(m), h(flip(m, [rng.integers(a * 8, b * 8)]))) for m in msgs])
            rows.append({"Design": name, "Flipped bytes": f"{a}-{b - 1}", "Mean avalanche %": d.mean() / 1.28,
                         "Min bits changed": int(d.min())})
    table_out(pd.DataFrame(rows), "E9_before_after",
              "ML distinguishability for the same comparison is reported in E5c.")


# ============================================================ main
def environment(mode):
    import sklearn
    import xgboost
    env = {"mode": mode, "config": CFG[mode], "seed": SEED, "rounds": R_FULL, "python": sys.version,
           "platform": platform.platform(), "processor": platform.processor(),
           "numpy": np.__version__, "pandas": pd.__version__, "scikit-learn": sklearn.__version__,
           "xgboost": xgboost.__version__, "date": time.strftime("%Y-%m-%d %H:%M:%S")}
    with open(os.path.join(OUT, "environment.json"), "w") as f:
        json.dump(env, f, indent=2)
    return env


EXPS = {"E1": e1_avalanche_rounds, "E2": e2_position_length, "E3": e3_sac_bic, "E5": e5_ml,
        "E6": e6_distinguisher, "E7": e7_nist, "E8": e8_throughput, "E9": e9_before_after}


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="small smoke-test run")
    ap.add_argument("--only", nargs="*", default=None, help="e.g. --only E1 E5  (E4 runs with E3)")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    OUT = a.out
    os.makedirs(OUT, exist_ok=True)
    mode = "quick" if a.quick else "full"
    cfg = CFG[mode]
    assert self_test(), "baseline self-test failed"
    env = environment(mode)
    SUMMARY.append(f"# FxP-Hash v2 - experimental results ({mode} run)\n\n"
                   f"Python {platform.python_version()}, numpy {env['numpy']}, scikit-learn "
                   f"{env['scikit-learn']}, xgboost {env['xgboost']}; seed {SEED}; {env['date']}.\n")
    log(f"Known-answer check: FxP-Hash v2('abc') = {FX.fxp_hash_hex(b'abc')}")
    t0 = time.time()
    for key, fn in EXPS.items():
        if a.only and key not in a.only:
            continue
        t = time.time()
        fn(cfg)
        log(f"[{key} finished in {time.time() - t:.0f} s]")
    with open(os.path.join(OUT, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(SUMMARY))
    log(f"\nAll done in {(time.time() - t0) / 60:.1f} min. Results in ./{OUT}/ (see summary.md)")


if __name__ == "__main__":
    main()
