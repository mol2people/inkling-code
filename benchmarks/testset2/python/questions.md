# Wearable data analysis · 15 coding questions (test set II)

Each question stands alone. Submit a complete function with imports or headers. Use Python 3 with NumPy, base R, C11 or Go standard library as indicated. Go submissions use package bench. Inputs are valid as specified. Preserve inputs. Use double precision for real arithmetic. Explain any requested complexity or numerical guarantee in at most three sentences.

## Medium

### 01 · Python · Stratified index draws
Implement boot_indices(labels, strata, B, seed) for equal-length one-dimensional arrays of string or numeric labels and strata. Group positions by the exact pair (label, stratum), keeping the two fields separate so a delimiter inside a label cannot merge distinct cells. For each cell draw B resamples with replacement of that cell's positions, each resample of length equal to the cell size. Build the generator as Generator(PCG64(int(seed))) and make results reproducible from this description: visit cells in ascending order of the pair (label first, then stratum, using each array's natural order), list a cell's positions in ascending index order, and make exactly one generator.choice(positions, size=(B, cell_size), replace=True) call per cell. Return an int64 array of shape (B, n). Empty input returns shape (B, 0).

### 02 · Python · Profile AR(1) criterion
Implement ar1_profile(y, t, phi) returning the profile negative log likelihood of a zero-mean stationary Gaussian AR(1) observed at strictly increasing integer days t. With q_i = phi^(t_i - t_(i-1)) and S = y_0^2 + sum_{i>=1} (y_i - q_i y_(i-1))^2/(1 - q_i^2), return n*log(S/n) + sum_{i>=1} log(1 - q_i^2), omitting additive constants. Return -inf when every y is zero. n>=1, 0<=phi<1, gaps up to 1e6. Require relative error <=1e-12 for series with magnitudes from 1e-200 to 1e200 and for phi within 1e-13 of 1.

### 03 · Python · Paired draw intervals
Implement paired_diff(point_a, point_b, A, B) for two equal-length 1-D point vectors and two bootstrap matrices of identical shape (nb, m), with m matching the point vectors. Raise ValueError unless both point vectors are 1-D and equal-length and both matrices are 2-D with that shape. Keep point columns where both point values are finite; diff is point_a - point_b on the kept columns. Keep matrix rows containing at least one finite value in A and at least one finite value in B. For kept rows and columns form A - B and return the type-7 2.5% and 97.5% percentiles down each column, ignoring NaN within a column, plus the number of kept rows. If no row or no column survives, return 0 kept rows and NaN bounds with the same length as diff. Never emit a warning for an all-NaN column. Preserve inputs.

### 04 · Python · RCS second derivative
Implement rcs_d2(x, knots) for numeric x and four strictly increasing finite knots. Return an (len(x), 2) array whose column j, for j=0,1, is the analytic second derivative with respect to x of the restricted cubic spline basis built from u = knots[j], c = knots[2] and d = knots[3]: (h(x-u) - (d-u)/(d-c)*h(x-c) + (c-u)/(d-c)*h(x-d))/(d-knots[0])^2, where h(z) = max(z,0)^3. The second derivative is 6 times the same bracket with h replaced by max(z,0). Clamp each finite x to at most d before evaluating so both columns are exactly zero for x <= knots[0] and for x >= d, including x near 1e300. Propagate NaN and infinities as NaN. Support empty and singleton x.

### 05 · Python · Bartlett spectrum
Implement bt_spectrum(dates, e, freqs, max_lag) for a strictly increasing integer-valued day vector dates, an aligned series e and nonempty frequencies in cycles/day. Let span = round(dates[-1] - dates[0]) and L = min(max_lag, span). Set g0 = mean(e*e) and, for k=1..L, set g_k to the mean of e_i*e_j over pairs i<j with dates[j] - dates[i] == k, or 0 when no pair has that lag. At each frequency f return g0 + 2*sum_{k=1..L} (1 - k/(L+1))*g_k*cos(2*pi*f*k). For n = 0 return NaN at every frequency; for n = 1, span and L are 0 and every frequency returns e[0]**2. Do not allocate an n by n array; n can be 6000 with L=20.

### 06 · Python · Banded sex counts
Implement band_counts(age, sex, edges) for aligned 1-D arrays and p+1 finite increasing edges. Count observations in the p half-open bands [edges[b], edges[b+1]), ignoring ages outside [edges[0], edges[-1]) and any non-finite age or sex. Sex must be exactly 0 or 1, with 0 male and 1 female. Return int64 counts of shape (p, 2) with female in column 0 and male in column 1, plus a boolean vector that is true where both counts are positive.

### 07 · Python · Repeat windows
Implement window_starts(days) for sorted distinct integer days. A start s must itself be an observed day. The window [s, s+180) must contain at least 90 observed days, and each of the six blocks [s+30b, s+30(b+1)) for b=0..5 must contain at least 10. Return a tuple of starts chosen greedily: scan candidate starts in increasing order and accept one when it is at least 180 days after the previously accepted start. Return an empty tuple when none qualify. Zero is a valid start.

### 08 · Python · Adjusted p-values
Implement adjust_pvalues(p) returning two float64 arrays of the same shape: Benjamini-Hochberg and Holm adjusted p-values. Ignore non-finite entries, leaving NaN in both outputs at the same positions; clip finite p to [0,1] and let m be the number of finite entries. With p_(1) <= ... <= p_(m) the sorted finite values, BH is min_{r' >= r} (m*p_(r')/r') and Holm is max_{r' <= r} ((m-r'+1)*p_(r')), each capped at 1 and assigned back to the original positions. Ties must receive equal adjusted values. Empty and all-NaN input return arrays of NaNs. Support non-contiguous input.

### 09 · Python · RTS smoother
Implement rts_smooth(y, t, var, phi, noise) for observations y at strictly increasing days t of a stationary Gaussian AR(1) latent process: x_0 ~ N(0, var), x_k = q_k*x_(k-1) + e_k with q_k = phi^(t_k - t_(k-1)) and Var(e_k) = var*(1 - q_k^2), and y_k = x_k + N(0, noise). Return the exact posterior mean and marginal posterior variance of each x_k given all observations, as two float arrays of length n. Use a Kalman filter and Rauch-Tung-Striebel smoother, keep the filtered covariance update in Joseph form, and clip returned variances at zero. n>=1, 0<phi<1, var>0, noise>0, including var and noise as small as 1e-12 and phi within 1e-13 of 1. Require relative error <=1e-6.

## Hard

### 10 · Python · Circular block draws
Implement circular_block_draws(e, dates, block, starts) for an aligned series e on strictly increasing integer dates and an integer matrix starts of shape (B, s). Let span = dates[-1] - dates[0] + 1 and pos = dates - dates[0]. For each row r, process starts[r] in the given order; for each start s select the observations whose circular calendar offset rel = (pos - s) mod span satisfies rel < block, order the selected values by increasing rel, and concatenate the resulting segments. Truncate each row to the first n values and return a float array of shape (B, n); each row is guaranteed to concatenate to at least n values. Raw date order is not the circular order when a block wraps past the last date. Preserve inputs.

### 11 · Python · Subspace REML
Implement reml_subspace_nll(z, Q, dates, v1, phi1, v2, phi2, v0). Q is n by r with orthonormal columns, dates are increasing, z has length r. Form the r by r matrix S = v1*Q^T K(phi1) Q + v2*Q^T K(phi2) Q + v0*I, where K(phi)[i,j] = phi^|dates[i] - dates[j]|. With L the lower Cholesky factor of S, return log(det(L)) + 0.5*||L^-1 z||^2. Return +inf if the factorization fails or the result is non-finite. r<=8 and n up to 6000; the implementation must not form an n by n matrix, so memory must stay linear in n. Require relative error <=1e-10 against dense linear algebra.

### 12 · Python · Noise-ratio weight
Implement supplier_weight(dates, s, e) returning a scalar in [0,1] or NaN. Align the three vectors, keep indices where both s and e are finite, and require at least 6 kept points. Consider consecutive kept-date gaps dt in 1..3 inclusive and require at least 5 such gaps. With scale = sqrt(dt), form ds = delta_s/scale, de = delta_e/scale and dp = de - ds over those gaps. Let denom be the sample variance of dp with ddof=1; return NaN if it is non-finite or <= 1e-10. Let num be the sample covariance of de and dp with ddof=1; return NaN if non-finite, otherwise clip(num/denom, 0, 1). Dates are increasing integers. Preserve inputs.

### 13 · Python · Band power contrast
Implement q_band(P_obs, P_null, freqs, lo, hi, delta_f) with aligned 1-D and 2-D float arrays. P_obs is finite and delta_f > 0. Select frequencies f with lo - 1e-12 <= f <= hi + 1e-12. If fewer than 2 are selected, return three NaNs. Let q = trapezoid(P_obs over the selected band)/delta_f. Each row of P_null gives a replicate; drop rows containing any non-finite value in the band, let b be the number kept, and return (q, NaN, NaN) if b<2. Otherwise let rep be each kept row's band integral divided by delta_f and return se = std(rep, ddof=1)/sqrt(b) and p = (1 + #{rep >= q})/(b+1). Return (q, se, p).

### 14 · Python · Parabolic peak period
Implement peak_refine(P, periods, freqs) returning a refined period at the highest spectral peak. Let i be the first index attaining the maximum of P. If i is the first or last index, return periods[i]. Otherwise fit the unique parabola through the three points (freqs[i-1:i+2], P[i-1:i+2]) using frequency as abscissa. If the leading coefficient is non-finite or nonnegative, or the vertex lies outside the closed interval spanned by the three frequencies, return periods[i] unchanged; otherwise return the reciprocal of the vertex frequency. All entries are finite, n >= 1, and P, periods and freqs are aligned 1-D float arrays with freqs increasing; periods need not equal 1/freqs. Preserve inputs.

### 15 · Python · HC3 sandwich
Implement ols_hc3(X, y) returning (theta, cov, resid, df) for a full-column-rank design X of shape (n, p). Compute theta by least squares, resid = y - X theta, leverage h_i = x_i^T (X^T X)^-1 x_i clipped to [0, 0.99], and the HC3 covariance (X^T X)^-1 X^T diag(resid_i^2/(1-h_i)^2) X (X^T X)^-1. Report df = n - p. Obtain (X^T X)^-1 from a Cholesky factorization rather than an explicit inverse. Return shapes (p,), (p,p), (n,) and an int; cov must be symmetric. Inputs are finite with n>p.
