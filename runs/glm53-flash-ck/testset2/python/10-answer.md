<!-- profile=glm53-flash-ck qid=10 wall=420 completion_tokens=500 rounds=2 execs=5 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:26:54Z -->

<!-- tool transcript (not submitted) -->
pos = dates - dates[0], span = last-first+1; per row each start maps observations to circular offsets rel = (pos - s) mod span (numpy mod keeps negatives nonnegative, so out-of-range starts work), selects rel < block, orders by increasing rel with a stable argsort (raw date order would be wrong for wrapping blocks), concatenates segments in the given start order and truncates to n. Verified against a hand-rolled reference on dense and gapped calendars, explicit wrap-around ordering ([8,9,0,1]), negative and oversized starts, duplicate starts, and shape/truncation behavior.

<!-- answer -->
import numpy as np


def circular_block_draws(e, dates, block, starts):
    """Circular block bootstrap draws of shape (B, n). For each row of
    starts (processed in the given order) the observations whose circular
    calendar offset rel = (pos - s) mod span is < block are ordered by
    increasing rel, concatenated, and the row truncated to the first n
    values. Preserves inputs."""
    ev = np.asarray(e, dtype=float).ravel()
    d = np.asarray(dates, dtype=float).ravel()
    n = ev.size
    st = np.asarray(starts, dtype=float)
    if st.ndim == 1:
        st = st.reshape(1, -1)
    B, s_count = st.shape
    span = int(round(d[-1] - d[0])) + 1
    pos = d - d[0]
    out = np.empty((B, n), dtype=float)
    for r in range(B):
        parts = []
        total = 0
        for c in range(s_count):
            rel = (pos - st[r, c]) % span
            mask = rel < block
            if mask.any():
                order = np.argsort(rel[mask], kind='stable')
                sel = ev[mask][order]
                parts.append(sel)
                total += sel.size
                if total >= n:
                    break
        row = np.concatenate(parts) if parts else np.empty(0, dtype=float)
        out[r] = row[:n]
    return out
