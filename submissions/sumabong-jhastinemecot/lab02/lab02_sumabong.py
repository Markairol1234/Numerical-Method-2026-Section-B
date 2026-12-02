"""
Numerical Methods — Lab 02: Reservoir Stage Analysis
Student: SUMABONG, JHASTINE MECOT | Section: BSCE - 3H

Run from this folder:
    python lab02_sumabong.py --input "Data 01.xlsx"

The script reads the Sensor Log sheet, reconstructs timestamps from Date + Time,
computes finite-difference derivatives, fits a four-parameter logistic model
using scipy.optimize.curve_fit (Levenberg-Marquardt), evaluates fit statistics,
integrates the fitted curve, and writes CSV, PNG, TXT, and HTML outputs.
"""
from pathlib import Path
import argparse
import base64
from io import BytesIO
import warnings

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy.optimize import curve_fit
from scipy.integrate import quad
from scipy import stats

STUDENT = "SUMABONG, JHASTINE MECOT"
SECTION = "BSCE - 3H"
HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"

def load_data(path):
    raw = pd.read_excel(path, sheet_name="Sensor Log", header=None)
    header = next((i for i in range(min(12, len(raw)))
                   if str(raw.iloc[i, 0]).strip() == "Reading"), None)
    if header is None:
        raise ValueError("Could not locate the 'Reading' header in Sensor Log.")
    data = raw.iloc[header + 1:, :5].copy()
    data.columns = ["Reading", "Timestamp_original", "Date", "Time", "Depth_m"]
    data = data.dropna(subset=["Reading", "Date", "Time", "Depth_m"]).copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    # Excel may store time as datetime.time or text; convert consistently.
    def to_timedelta(v):
        if pd.isna(v):
            return pd.NaT
        if hasattr(v, "hour"):
            return pd.Timedelta(hours=v.hour, minutes=v.minute,
                                seconds=v.second, microseconds=v.microsecond)
        return pd.to_timedelta(str(v))
    data["Time_delta"] = data["Time"].apply(to_timedelta)
    data["Timestamp"] = data["Date"].dt.normalize() + data["Time_delta"]
    data["Depth_m"] = pd.to_numeric(data["Depth_m"], errors="coerce")
    data = data.dropna(subset=["Timestamp", "Depth_m"])
    data = data.sort_values("Timestamp").drop_duplicates("Timestamp").reset_index(drop=True)
    if len(data) < 3:
        raise ValueError("At least three valid readings are required.")
    seconds = (data["Timestamp"] - data["Timestamp"].iloc[0]).dt.total_seconds()
    data["Time_h"] = seconds / 3600.0
    if np.any(np.diff(data["Time_h"]) <= 0):
        raise ValueError("Observation timestamps must be strictly increasing.")
    return data

def finite_differences(t, y):
    """Three-point forward/backward differences at boundaries and central differences inside."""
    n = len(y)
    d1 = np.empty(n, dtype=float)
    d2 = np.empty(n, dtype=float)
    # First derivative: 3-point forward/backward at ends, central inside.
    d1[0] = (-3*y[0] + 4*y[1] - y[2]) / (t[2]-t[0]) * 2
    d1[-1] = (3*y[-1] - 4*y[-2] + y[-3]) / (t[-1]-t[-3]) * 2
    # For equally spaced data, standard central difference.
    dt = np.diff(t)
    if not np.allclose(dt, dt[0], rtol=1e-6, atol=1e-10):
        # Nonuniform central differences via quadratic local polynomial.
        d1 = np.gradient(y, t, edge_order=2)
        d2 = np.gradient(d1, t, edge_order=2)
        return d1, d2
    h = dt[0]
    d1[0] = (-3*y[0] + 4*y[1] - y[2])/(2*h)
    d1[-1] = (3*y[-1] - 4*y[-2] + y[-3])/(2*h)
    d1[1:-1] = (y[2:] - y[:-2])/(2*h)
    # Second derivative: one-sided three-point at ends; central inside.
    d2[0] = (y[0] - 2*y[1] + y[2])/(h*h)
    d2[-1] = (y[-3] - 2*y[-2] + y[-1])/(h*h)
    d2[1:-1] = (y[2:] - 2*y[1:-1] + y[:-2])/(h*h)
    return d1, d2

def logistic(t, c, a, k, t0):
    z = np.clip(-k*(t-t0), -700, 700)
    return c + a/(1.0 + np.exp(z))

def fig_save(fig, filename):
    path = OUT / filename
    fig.savefig(path, dpi=160, bbox_inches="tight")
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight")
    import base64
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    plt.close(fig)
    return encoded

def run(input_path):
    OUT.mkdir(parents=True, exist_ok=True)
    df = load_data(input_path)
    t = df["Time_h"].to_numpy(float)
    y = df["Depth_m"].to_numpy(float)
    d1, d2 = finite_differences(t, y)
    idx = int(np.argmax(d1))
    max_rate, max_rate_time = float(d1[idx]), float(t[idx])
    sign_changes = np.where(np.diff(np.sign(d2)) != 0)[0]
    if len(sign_changes):
        inflection_note = ("The computed second derivative changes sign near "
                           f"{t[sign_changes[0]]:.3f} h; this indicates a change "
                           "in the trend of the rate of stage change.")
    else:
        inflection_note = "No second-derivative sign change was detected in the sampled interval."

    # Data-derived initial estimates (not arbitrary fixed guesses).
    ymin, ymax = float(np.min(y)), float(np.max(y))
    c0 = ymin
    a0 = ymax - ymin
    half_level = ymin + 0.5*a0
    t0_guess = float(t[np.argmin(np.abs(y-half_level))])
    k0 = 4.0 / max(float(t[-1]-t[0]), 1e-9)
    p0 = [c0, a0, k0, t0_guess]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        popt, pcov = curve_fit(logistic, t, y, p0=p0, method="lm", maxfev=100000)
    fit = logistic(t, *popt)
    residual = y-fit
    n, p = len(y), len(popt)
    dof = n-p
    sse = float(np.sum(residual**2))
    sst = float(np.sum((y-np.mean(y))**2))
    r2 = 1-sse/sst if sst else float("nan")
    estimate_se = float(np.sqrt(sse/dof))
    perr = np.sqrt(np.maximum(np.diag(pcov), 0))
    tstats = np.divide(popt, perr, out=np.full_like(popt, np.nan), where=perr>0)
    pvals = 2*stats.t.sf(np.abs(tstats), dof)
    area, area_err = quad(lambda x: float(logistic(x, *popt)), float(t[0]), float(t[-1]))
    trap = float(np.trapezoid(fit, t))
    timestamps = df["Timestamp"]

    # Detailed computed results table.
    result_df = pd.DataFrame({
        "Reading": df["Reading"], "Timestamp": timestamps, "Time (h)": t,
        "Depth (m)": y, "First derivative (m/h)": d1,
        "Second derivative (m/h^2)": d2, "Logistic fitted depth (m)": fit,
        "Residual (m)": residual
    })
    result_df.to_csv(OUT/"lab02_computed_results.csv", index=False, float_format="%.10g")

    plots = {}
    fig, ax = plt.subplots(figsize=(11,4.5))
    ax.plot(timestamps, y, ".-", ms=4, lw=1, label="Measured depth")
    ax.set(title="Reservoir Stage — Measured Data", xlabel="Date and time (PHT)", ylabel="Depth (m)")
    ax.grid(alpha=.3); ax.legend(); ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M"))
    fig.autofmt_xdate(); plots["raw"] = fig_save(fig,"01_sensor_log.png")

    fig, axes = plt.subplots(2,1,figsize=(11,7),sharex=True)
    axes[0].plot(timestamps,d1,lw=1); axes[0].axhline(0,lw=.8)
    axes[0].scatter([timestamps.iloc[idx]],[max_rate],zorder=3,label=f"Maximum = {max_rate:.5f} m/h")
    axes[0].set(ylabel="dh/dt (m/h)",title="First Derivative — Rate of Stage Change"); axes[0].legend(); axes[0].grid(alpha=.3)
    axes[1].plot(timestamps,d2,lw=1); axes[1].axhline(0,lw=.8)
    axes[1].set(xlabel="Date and time (PHT)",ylabel="d²h/dt² (m/h²)",title="Second Derivative — Change in Rate"); axes[1].grid(alpha=.3)
    fig.autofmt_xdate(); plots["deriv"] = fig_save(fig,"02_finite_difference_derivatives.png")

    fig, ax = plt.subplots(figsize=(11,4.5))
    ax.plot(timestamps,y,".",ms=4,label="Measured")
    ax.plot(timestamps,fit,lw=2,label="Four-parameter logistic fit")
    ax.set(title="Logistic Curve Fit",xlabel="Date and time (PHT)",ylabel="Depth (m)")
    ax.grid(alpha=.3); ax.legend(); fig.autofmt_xdate()
    plots["fit"] = fig_save(fig,"03_logistic_curve_fit.png")

    fig, ax = plt.subplots(figsize=(11,4))
    ax.axhline(0,color="black",lw=.8); ax.plot(timestamps,residual,".",ms=4)
    ax.set(title="Residuals (Measured − Fitted)",xlabel="Date and time (PHT)",ylabel="Residual (m)")
    ax.grid(alpha=.3); fig.autofmt_xdate()
    plots["resid"] = fig_save(fig,"04_residuals.png")

    fig, ax = plt.subplots(figsize=(11,4.5))
    ax.plot(timestamps,fit,lw=2,label="Fitted logistic curve")
    ax.fill_between(timestamps,fit,0,alpha=.2,label="Integrated region (baseline = 0)")
    ax.set(title=f"Area Under Fitted Curve = {area:.4f} m·h",xlabel="Date and time (PHT)",ylabel="Depth (m)")
    ax.grid(alpha=.3); ax.legend(); fig.autofmt_xdate()
    plots["area"] = fig_save(fig,"05_area_under_curve.png")

    params = []
    for name, value, se, ts, pv in zip(["c (lower asymptote)","a (amplitude)","k (rate, 1/h)","t0 (inflection time, h)"],popt,perr,tstats,pvals):
        params.append((name,float(value),float(se),float(ts),float(pv)))
    summary = [
        f"Student: {STUDENT}", f"Section: {SECTION}", "Activity: Numerical Methods Lab 02 — Reservoir Stage Analysis",
        f"Number of valid readings: {n}", f"Observation start: {timestamps.iloc[0]} PHT",
        f"Observation end: {timestamps.iloc[-1]} PHT", f"Elapsed time: {t[-1]-t[0]:.4f} h",
        f"Sampling interval (median): {np.median(np.diff(t)):.4f} h",
        f"Depth range: {y.min():.4f} to {y.max():.4f} m",
        f"Maximum first derivative: {max_rate:.8f} m/h at t = {max_rate_time:.4f} h",
        f"Second derivative interpretation: {inflection_note}",
        "Model: h(t) = c + a / (1 + exp(-k(t - t0)))",
        "Initial parameter estimates were derived from the observed minimum, range, midpoint level, and observation duration.",
        "Fitting method: scipy.optimize.curve_fit, Levenberg-Marquardt (method='lm')",
        f"SSE: {sse:.10f}", f"SST: {sst:.10f}", f"R-squared: {r2:.10f}",
        f"Standard error of estimate: {estimate_se:.8f} m", f"Degrees of freedom: {dof}",
        f"Area under fitted curve (adaptive quadrature): {area:.10f} m·h",
        f"Area under fitted curve (trapezoidal cross-check): {trap:.10f} m·h",
        "Parameter estimates:"
    ]
    for name,value,se,ts,pv in params:
        summary.append(f"  {name}: {value:.10g} | SE={se:.6g} | t={ts:.6g} | p={pv:.6g}")
    summary += ["", "Data handling note: timestamps were reconstructed from the workbook's Date and Time fields.",
                "The workbook's original Timestamp column was not used because it did not agree with Date + Time."]
    (OUT/"lab02_summary.txt").write_text("\n".join(summary),encoding="utf-8")

    # HTML dashboard embeds all generated figures and computed values.
    def img(key,alt):
        return f'<img alt="{alt}" src="data:image/png;base64,{plots[key]}" />'
    rows = "".join(f"<tr><td>{a}</td><td>{b:.8g}</td><td>{c:.5g}</td><td>{d:.5g}</td><td>{e:.5g}</td></tr>" for a,b,c,d,e in params)
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lab 02 — {STUDENT}</title><style>
body{{font-family:Arial,sans-serif;max-width:1100px;margin:30px auto;padding:0 18px;background:#f5f7fa;color:#20252b}}
header,section{{background:white;padding:22px;margin:16px 0;border-radius:10px;box-shadow:0 2px 8px #0001}}
h1,h2{{color:#17365d}}img{{width:100%;height:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}
td,th{{border:1px solid #ccd3dc;padding:9px;text-align:left}}th{{background:#edf2f7}}
.metric{{display:inline-block;background:#edf2f7;padding:12px 16px;margin:5px;border-radius:8px}}
small{{color:#59636e}}code{{background:#edf2f7;padding:2px 5px}}</style></head><body>
<header><h1>Reservoir Stage Analysis — Lab 02</h1><p><b>{STUDENT}</b> | {SECTION}</p>
<p>Numerical Methods — finite differences, nonlinear curve fitting, statistical evaluation, and numerical integration.</p>
<div class="metric"><b>{n}</b><br>valid readings</div><div class="metric"><b>{t[-1]-t[0]:.2f} h</b><br>observation period</div>
<div class="metric"><b>{max_rate:.5f} m/h</b><br>maximum dh/dt</div><div class="metric"><b>R² = {r2:.5f}</b><br>logistic fit</div></header>
<section><h2>1. Measured Reservoir Stage</h2>{img("raw","Measured reservoir depth over time")}</section>
<section><h2>2. Finite-Difference Derivatives</h2><p>Three-point forward and backward differences are used at the boundaries; central differences are used for interior readings.</p>
<p>Maximum rate: <b>{max_rate:.8f} m/h</b> at elapsed time <b>{max_rate_time:.4f} h</b>.</p><p>{inflection_note}</p>{img("deriv","First and second derivatives")}</section>
<section><h2>3. Four-Parameter Logistic Curve Fit</h2><p><code>h(t) = c + a / (1 + exp(-k(t - t0)))</code></p>
<p>Fitting method: Levenberg–Marquardt. Initial estimates are data-derived, not arbitrary fixed values.</p>{img("fit","Logistic fitted curve")}
<h3>Parameter estimates</h3><table><tr><th>Parameter</th><th>Estimate</th><th>Std. error</th><th>t statistic</th><th>p-value</th></tr>{rows}</table>
<h3>Fit statistics</h3><p>SSE = {sse:.8g}; SST = {sst:.8g}; R² = {r2:.8g}; standard error = {estimate_se:.8g} m; degrees of freedom = {dof}.</p>
{img("resid","Residual plot")}<p>Residuals should be assessed for visible structure; a high R² alone does not prove that the model is appropriate.</p></section>
<section><h2>4. Numerical Integration</h2><p>Area under the fitted depth curve from t = {t[0]:.3f} h to t = {t[-1]:.3f} h:</p>
<p><b>Adaptive quadrature:</b> {area:.8f} m·h</p><p><b>Trapezoidal cross-check:</b> {trap:.8f} m·h</p>{img("area","Area under logistic fitted curve")}
<p><small>The integral is depth multiplied by time (m·h); it is not a volume unless a suitable reservoir area relationship is supplied.</small></p></section>
<section><h2>5. Data and Reproducibility Notes</h2><ul><li>Source workbook: Data 01.xlsx, worksheet Sensor Log.</li><li>Time values were reconstructed from Date and Time because the workbook Timestamp field is inconsistent.</li><li>Observed readings: {n}; median sampling interval: {np.median(np.diff(t)):.2f} h.</li><li>Detailed calculated values: <code>outputs/lab02_computed_results.csv</code>.</li><li>Summary: <code>outputs/lab02_summary.txt</code>.</li></ul></section>
</body></html>"""
    (HERE/"lab02_sumabong.html").write_text(html,encoding="utf-8")
    return summary

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",default=str(HERE/"Data 01.xlsx"))
    args=parser.parse_args()
    summary=run(Path(args.input))
    print("\n".join(summary))
    print(f"\nHTML dashboard: {HERE/'lab02_sumabong.html'}")
    print(f"Output folder: {OUT}")

if __name__=="__main__":
    main()
