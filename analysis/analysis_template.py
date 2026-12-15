#!/usr/bin/env python3
"""
analysis_template.py
Scoring and correlation pipeline for doomscrolling and emotional-affect survey data.

What it does
  1. Loads a CSV you supply (one row per participant).
  2. Checks every item is inside its allowed response range.
  3. Reverse-scores items listed in the config.
  4. Scores each scale as the mean of its items (prorated: a scale score is
     only computed when at least `min_item_prop` of its items are answered).
  5. Reports reliability (Cronbach's alpha, corrected item-total correlations).
  6. Runs Pearson and Spearman correlations between all scale scores, with
     bootstrap 95% CIs and Holm and Benjamini-Hochberg corrected p-values.
  7. Optionally runs partial correlations controlling for covariates.
  8. Writes CSV tables plus a markdown report with provenance (input file
     SHA-256, row count, timestamp, config used).

What it never does
  - It never invents data. The only random data it can produce is in
    --selftest mode, and every output of that mode is stamped SIMULATED.
  - It does not ship copyrighted questionnaire wording. You map your own
    column names to scales in the JSON config.

Usage
  python analysis_template.py --data data/my_survey.csv --config analysis/config_example.json --out results/
  python analysis_template.py --selftest --config analysis/config_example.json --out selftest_output/

License: MIT
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SIM_BANNER = "SIMULATED DATA - PIPELINE TEST ONLY - NOT RESEARCH RESULTS"


# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------
def load_config(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    if "scales" not in cfg or not cfg["scales"]:
        raise ValueError("Config needs a non-empty 'scales' object.")
    for name, sc in cfg["scales"].items():
        for key in ("items", "min", "max"):
            if key not in sc:
                raise ValueError(f"Scale '{name}' is missing '{key}'.")
        if sc["min"] >= sc["max"]:
            raise ValueError(f"Scale '{name}': min must be below max.")
        unknown = set(sc.get("reverse", [])) - set(sc["items"])
        if unknown:
            raise ValueError(f"Scale '{name}': reverse items not in item list: {sorted(unknown)}")
    cfg.setdefault("min_item_prop", 0.8)
    cfg.setdefault("covariates", [])
    cfg.setdefault("id_column", None)
    cfg.setdefault("n_bootstrap", 2000)
    cfg.setdefault("seed", 12345)
    return cfg


# --------------------------------------------------------------------------
# Data checks and scoring
# --------------------------------------------------------------------------
def validate(df: pd.DataFrame, cfg: dict) -> list[str]:
    """Return a list of human-readable problems. Out-of-range values are set to NaN."""
    problems = []
    for name, sc in cfg["scales"].items():
        missing = [c for c in sc["items"] if c not in df.columns]
        if missing:
            raise KeyError(f"Scale '{name}': columns not found in CSV: {missing}")
        for col in sc["items"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            bad = df[col].notna() & ((df[col] < sc["min"]) | (df[col] > sc["max"]))
            if bad.any():
                problems.append(
                    f"{col}: {int(bad.sum())} value(s) outside {sc['min']}-{sc['max']} set to missing"
                )
                df.loc[bad, col] = np.nan
    for cov in cfg["covariates"]:
        if cov not in df.columns:
            raise KeyError(f"Covariate '{cov}' not found in CSV.")
        df[cov] = pd.to_numeric(df[cov], errors="coerce")
    return problems


def reverse_score(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    out = df.copy()
    for sc in cfg["scales"].values():
        for col in sc.get("reverse", []):
            out[col] = sc["min"] + sc["max"] - out[col]
    return out


def score_scales(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    scores = pd.DataFrame(index=df.index)
    for name, sc in cfg["scales"].items():
        block = df[sc["items"]]
        answered = block.notna().sum(axis=1)
        need = int(np.ceil(cfg["min_item_prop"] * len(sc["items"])))
        scores[name] = block.mean(axis=1).where(answered >= need)
    return scores


# --------------------------------------------------------------------------
# Reliability
# --------------------------------------------------------------------------
def cronbach_alpha(block: pd.DataFrame) -> float:
    block = block.dropna()
    k = block.shape[1]
    if k < 2 or len(block) < 3:
        return float("nan")
    item_var = block.var(axis=0, ddof=1).sum()
    total_var = block.sum(axis=1).var(ddof=1)
    if total_var == 0:
        return float("nan")
    return float(k / (k - 1) * (1 - item_var / total_var))


def reliability_table(df: pd.DataFrame, cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows, item_rows = [], []
    for name, sc in cfg["scales"].items():
        block = df[sc["items"]]
        complete = block.dropna()
        rows.append(
            {
                "scale": name,
                "n_items": len(sc["items"]),
                "n_complete_cases": len(complete),
                "cronbach_alpha": round(cronbach_alpha(block), 3),
                "validated_instrument": sc.get("validated", False),
                "source": sc.get("source", ""),
            }
        )
        if len(sc["items"]) >= 3 and len(complete) >= 3:
            total = complete.sum(axis=1)
            for col in sc["items"]:
                rest = total - complete[col]
                r = complete[col].corr(rest) if complete[col].std() > 0 else np.nan
                item_rows.append(
                    {
                        "scale": name,
                        "item": col,
                        "corrected_item_total_r": round(float(r), 3),
                        "alpha_if_deleted": round(cronbach_alpha(complete.drop(columns=col)), 3),
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(item_rows)


# --------------------------------------------------------------------------
# Correlations
# --------------------------------------------------------------------------
def holm(pvals: np.ndarray) -> np.ndarray:
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adj[idx] = min(1.0, running)
    return adj


def benjamini_hochberg(pvals: np.ndarray) -> np.ndarray:
    p = np.asarray(pvals, float)
    m = len(p)
    order = np.argsort(p)[::-1]
    adj = np.empty(m)
    running = 1.0
    for i, idx in enumerate(order):
        rank = m - i
        running = min(running, p[idx] * m / rank)
        adj[idx] = running
    return adj


def bootstrap_ci(x: np.ndarray, y: np.ndarray, method: str, n_boot: int, rng) -> tuple[float, float]:
    n = len(x)
    if n < 10:
        return (float("nan"), float("nan"))
    idx = rng.integers(0, n, size=(n_boot, n))
    xb, yb = np.asarray(x, float)[idx], np.asarray(y, float)[idx]
    if method == "spearman":
        xb = stats.rankdata(xb, axis=1)
        yb = stats.rankdata(yb, axis=1)
    xc = xb - xb.mean(axis=1, keepdims=True)
    yc = yb - yb.mean(axis=1, keepdims=True)
    denom = np.sqrt((xc**2).sum(axis=1) * (yc**2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        rs = np.where(denom > 0, (xc * yc).sum(axis=1) / denom, np.nan)
    rs = rs[~np.isnan(rs)]
    if len(rs) < n_boot * 0.9:
        return (float("nan"), float("nan"))
    return (float(np.percentile(rs, 2.5)), float(np.percentile(rs, 97.5)))


def residualize(y: pd.Series, covs: pd.DataFrame) -> pd.Series:
    X = np.column_stack([np.ones(len(covs)), covs.to_numpy(float)])
    beta, *_ = np.linalg.lstsq(X, y.to_numpy(float), rcond=None)
    return pd.Series(y.to_numpy(float) - X @ beta, index=y.index)


def correlation_table(scores: pd.DataFrame, covs: pd.DataFrame | None, cfg: dict) -> pd.DataFrame:
    rng = np.random.default_rng(cfg["seed"])
    names = list(scores.columns)
    rows = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            pair = scores[[a, b]]
            if covs is not None:
                pair = pair.join(covs)
            pair = pair.dropna()
            n = len(pair)
            if n < 5:
                continue
            for method in ("pearson", "spearman"):
                x, y = pair[a], pair[b]
                kind = "zero_order"
                if covs is not None and covs.shape[1] > 0:
                    x = residualize(x, pair[covs.columns])
                    y = residualize(y, pair[covs.columns])
                    kind = "partial"
                func = stats.pearsonr if method == "pearson" else stats.spearmanr
                r, p = func(x, y)
                # partial correlations lose one df per covariate
                if kind == "partial":
                    k = covs.shape[1]
                    df_ = n - 2 - k
                    t = r * np.sqrt(df_ / max(1e-12, 1 - r**2))
                    p = 2 * stats.t.sf(abs(t), df_)
                lo, hi = bootstrap_ci(x.to_numpy(), y.to_numpy(), method, cfg["n_bootstrap"], rng)
                rows.append(
                    {
                        "var_1": a,
                        "var_2": b,
                        "type": kind,
                        "method": method,
                        "n": n,
                        "r": round(float(r), 3),
                        "ci95_low": round(lo, 3),
                        "ci95_high": round(hi, 3),
                        "p_raw": float(p),
                    }
                )
    out = pd.DataFrame(rows)
    if not out.empty:
        # correct within each family (one call of this function = one type)
        for method in ("pearson", "spearman"):
            mask = out["method"] == method
            out.loc[mask, "p_holm"] = holm(out.loc[mask, "p_raw"].to_numpy())
            out.loc[mask, "p_bh"] = benjamini_hochberg(out.loc[mask, "p_raw"].to_numpy())
    return out


# --------------------------------------------------------------------------
# Self-test data (clearly labeled, never mixed with real data)
# --------------------------------------------------------------------------
def make_selftest_data(cfg: dict, n: int = 300) -> pd.DataFrame:
    """Random integers inside each scale's range. No structure is built in on
    purpose, so any 'correlation' in the output is noise and means nothing."""
    rng = np.random.default_rng(cfg["seed"])
    df = pd.DataFrame({"participant_id": [f"SIM{i:04d}" for i in range(n)]})
    for sc in cfg["scales"].values():
        for col in sc["items"]:
            df[col] = rng.integers(sc["min"], sc["max"] + 1, size=n)
    for cov in cfg["covariates"]:
        df[cov] = rng.integers(18, 60, size=n) if "age" in cov else rng.uniform(0, 8, size=n).round(1)
    # sprinkle some missingness and one out-of-range value to exercise the checks
    first_item = next(iter(cfg["scales"].values()))["items"][0]
    df.loc[rng.choice(n, 10, replace=False), first_item] = np.nan
    df.loc[0, first_item] = 99
    df["_simulated"] = True
    return df


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_report(out: Path, meta: dict, problems, desc, rel, corr, simulated: bool):
    lines = []
    if simulated:
        lines += [f"# {SIM_BANNER}", "", "Do not cite, chart, or report any number in this file.", ""]
    lines += [
        "# Analysis report",
        "",
        f"- Generated: {meta['timestamp']}",
        f"- Input: {meta['input']}",
        f"- Input SHA-256: {meta['sha256']}",
        f"- Rows: {meta['n_rows']}",
        f"- Script version: {meta['version']}",
        "",
        "## Data checks",
        "",
    ]
    lines += [f"- {p}" for p in problems] or ["- No out-of-range values found."]
    lines += ["", "## Descriptives", "", desc.to_markdown(), "", "## Reliability", "", rel.to_markdown(index=False), ""]
    unvalidated = rel.loc[~rel["validated_instrument"].astype(bool), "scale"].tolist()
    if unvalidated:
        lines += [
            f"Note: these scales are draft or exploratory and not yet validated: {', '.join(unvalidated)}. "
            "Treat their results as hypothesis-generating only.",
            "",
        ]
    lines += ["## Correlations", ""]
    lines += [corr.to_markdown(index=False) if not corr.empty else "Not enough data for correlations."]
    lines += [
        "",
        "## Reading this report",
        "",
        "- Correlation is not causation. These are cross-sectional associations.",
        "- Use p_holm or p_bh, not p_raw, when you test many pairs.",
        "- A bootstrap CI that crosses zero means the direction of the effect is uncertain.",
    ]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
VERSION = "0.1.0"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, help="Path to your survey CSV")
    ap.add_argument("--config", type=Path, required=True, help="JSON config mapping columns to scales")
    ap.add_argument("--out", type=Path, required=True, help="Output folder")
    ap.add_argument("--selftest", action="store_true", help="Run on random labeled data to check the pipeline")
    args = ap.parse_args(argv)

    if bool(args.data) == bool(args.selftest):
        ap.error("Give exactly one of --data or --selftest.")

    cfg = load_config(args.config)
    args.out.mkdir(parents=True, exist_ok=True)

    if args.selftest:
        df = make_selftest_data(cfg)
        src = args.out / "SIMULATED_selftest_input.csv"
        df.to_csv(src, index=False)
        simulated = True
    else:
        src = args.data
        df = pd.read_csv(src)
        if "_simulated" in df.columns:
            sys.exit("Refusing to run: this file is marked as simulated self-test data. Use real data.")
        simulated = False

    problems = validate(df, cfg)
    df_r = reverse_score(df, cfg)
    scores = score_scales(df_r, cfg)
    if cfg["id_column"] and cfg["id_column"] in df.columns:
        scores.insert(0, cfg["id_column"], df[cfg["id_column"]])

    score_cols = list(cfg["scales"].keys())
    desc = scores[score_cols].describe().T.round(3)
    desc["missing"] = scores[score_cols].isna().sum()
    rel, items = reliability_table(df_r, cfg)

    corr_zero = correlation_table(scores[score_cols], None, cfg)
    corr_all = corr_zero
    if cfg["covariates"]:
        corr_part = correlation_table(scores[score_cols], df[cfg["covariates"]], cfg)
        corr_all = pd.concat([corr_zero, corr_part], ignore_index=True)

    prefix = "SIMULATED_" if simulated else ""
    scores.to_csv(args.out / f"{prefix}scale_scores.csv", index=False)
    rel.to_csv(args.out / f"{prefix}reliability.csv", index=False)
    items.to_csv(args.out / f"{prefix}item_total.csv", index=False)
    corr_all.to_csv(args.out / f"{prefix}correlations.csv", index=False)

    meta = {
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "input": str(src),
        "sha256": sha256(src),
        "n_rows": len(df),
        "version": VERSION,
    }
    (args.out / f"{prefix}run_metadata.json").write_text(
        json.dumps({**meta, "simulated": simulated, "config": cfg}, indent=2), encoding="utf-8"
    )
    write_report(args.out, meta, problems, desc, rel, corr_all, simulated)
    print(("[" + SIM_BANNER + "] " if simulated else "") + f"Done. Wrote outputs to {args.out}/")


if __name__ == "__main__":
    main()
