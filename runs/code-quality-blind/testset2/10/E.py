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