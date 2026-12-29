"""The judge chosen on the choosing files: choose.py asked.pkl judge.json  (rules: RULES.md). Prints each setting."""
import sys, json, pickle, numpy as np
CHECK = 0.2
def x(f):
    """What judge B sees of a part (ask.py's row)."""
    return [f[1], f[7] == 1, f[7] <= 2, f[2] / 12, f[3], f[4], np.log(f[5])]
def learned(O):
    X = np.array([x(f) for o in O for f, _ in o["parts"]], float); y = np.array([s for o in O for _, s in o["parts"]], float)
    m, sd = X.mean(0), X.std(0) + 1e-9; Z = np.c_[(X - m) / sd, np.ones(len(X))]; w = np.zeros(Z.shape[1])
    for _ in range(3000):
        p = 1 / (1 + np.exp(-Z @ w)); w -= 0.5 * (Z.T @ (p - y) / len(y) + 1e-3 * np.r_[w[:-1], 0])
    return dict(mean=m.tolist(), sd=sd.tolist(), w=w.tolist())
def chance(J, f):
    return 1 / (1 + np.exp(-(np.r_[(np.array(x(f), float) - J["mean"]) / J["sd"], 1] @ J["w"])))
def settings(J):
    yield "the check alone", lambda f: False
    for r in (1, 2, 3): yield f"A, rank {r} or better", lambda f, r=r: f[7] <= r
    for t in (0.3, 0.5, 0.7): yield f"B, chance {t} or more", lambda f, t=t: chance(J, f) >= t
def scores(O, accept):
    """Mean F1 (percent) of the right names, and of the hard and any wrong names with what they have without a hint."""
    out = {}
    for kind in ("right", "hard", "any"):
        A = [(o["plain"], *o["asked"][kind]) for o in O if kind in o["asked"]]
        use = np.array([f[6] >= CHECK or accept(f) for _, f, _ in A]); plain = np.array([a[0] for a in A]); led = np.array([a[2] for a in A])
        out[kind] = (len(A), 100 * plain.mean(), 100 * np.where(use, led, plain).mean(), 100 * use.mean(), 100 * led.mean())
    return out
def show(O, J):
    rows = []
    for name, accept in settings(J):
        s = scores(O, accept); rows.append((name, s))
        print(f"{name:24} right {s['right'][2]:6.2f} (used {s['right'][3]:3.0f}%)   hard wrong {s['hard'][2]:6.2f} (no hint {s['hard'][1]:.2f}, used {s['hard'][3]:3.0f}%)   any wrong {s['any'][2]:6.2f} (no hint {s['any'][1]:.2f}, used {s['any'][3]:3.0f}%)")
    return rows
if __name__ == "__main__":
    O = pickle.load(open(sys.argv[1], "rb")); J = learned([o for o in O if o["group"] == "learn"]); C = [o for o in O if o["group"] == "choose"]
    s = scores(C, lambda f: True); print(f"choosing files {len(C)}; no hint: right {s['right'][1]:.2f}; always: right {s['right'][4]:.2f}, hard wrong {s['hard'][4]:.2f}, any wrong {s['any'][4]:.2f}")
    rows = show(C, J); json.dump(J, open(sys.argv[2], "w"))
    ok = [(n, s) for n, s in rows[1:] if s["hard"][2] >= s["hard"][1] - 3]
    best = max(ok, key=lambda r: r[1]["right"][2]) if ok else None
    print("chosen:", best[0] if best and best[1]["right"][2] > rows[0][1]["right"][2] else "none: the round stops")
