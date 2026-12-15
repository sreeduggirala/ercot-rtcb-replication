"""R1: DA-RT spread per ancillary product, 2026-02-01 to 12-05. Daily means; Newey-West t (14 lags) and a 14-day
moving-block bootstrap. Run from the repository root.
In the research code these intervals came from bands.py, whose random stream was shared with a superseded scarcity model
(archive/). The estimator is unchanged; the stream here is its own, so interval ends can differ by about a cent."""
import numpy as np
import pandas as pd

B, L = 20000, 14
rng = np.random.default_rng(0)
J = pd.read_csv("data/rtcb_as_panel.csv", parse_dates=["d"])
J = J[(J.d >= "2026-02-01") & (J.d <= "2026-12-05")]
for k in ["REGUP", "REGDN", "RRS", "ECRS", "NSPIN"]:
    s = (J[k + "_D"] - J[k + "_R"]).groupby(J.d).mean().values
    n, u = len(s), s - s.mean()
    v = u @ u / n + sum(2 * (1 - l / (L + 1)) * (u[l:] @ u[:-l]) / n for l in range(1, L + 1))
    se = np.sqrt(v / n)
    i = rng.integers(0, n - L + 1, (B, int(np.ceil(n / L))))
    b = s[(i[:, :, None] + np.arange(L)).reshape(B, -1)[:, :n]].mean(1)
    q = np.percentile(b, [2.5, 5, 95, 97.5])
    print(f"{k:6s} spread {s.mean():.3f}  HAC t {s.mean() / se:.1f}  HAC 95% [{s.mean() - 1.96 * se:.3f}, {s.mean() + 1.96 * se:.3f}]  "
          f"block-bootstrap 90% [{q[1]:.2f}, {q[2]:.2f}], 95% [{q[0]:.2f}, {q[3]:.2f}]  days {n}")
