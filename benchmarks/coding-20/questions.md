# Wearable data analysis · 20 coding questions

Each question stands alone. Submit a complete function with imports or headers. Use Python 3 with NumPy, base R, C11 or Go standard library as indicated. Go submissions use package bench. Inputs are valid as specified. Preserve inputs. Use double precision for real arithmetic. Explain any requested complexity or numerical guarantee in at most three sentences.

## Easy

### 01 · Python · Age sensitivity
Implement ages(day, birth) for an integer day relative to 1970-01-01 and integer birth year. Return a tuple of three integer ages on the given day, assuming birthdays on December 1, January 1 and December 31 respectively, in that order. Include the birthday itself. Support pre-epoch dates within years 1 through 9999.

### 02 · R · Annual change
Implement rate(dq, dt) for equal-length numeric vectors of endpoint changes and elapsed years. Fit a zero-intercept least-squares slope of change on time. Keep only finite pairs with positive time. Return NaN if none survive.

### 03 · C · Block capacities
Implement void blocks(const int *days, int n, int start, int out[6]). Overwrite all six counts of distinct qualifying days in successive 30-day blocks starting at start, left inclusive, right exclusive. Input days are sorted and unique. Ignore dates outside the window. Dates and start lie within ±100000.

### 04 · Go · Date fingerprint
Implement Fingerprint(days []int64) string. Hash the supplied sorted days in order as concatenated little-endian signed 64-bit words using SHA-256. Return lowercase hex. Empty input hashes the empty byte string.

### 05 · Python · Pointwise uncertainty
Implement se(X, V) for real arrays of shapes (n,p) and (p,p). Return a vector of standard errors of predictions with coefficient covariance V. Clip negative variances to zero. Do not allocate an n by n array.

## Medium

### 06 · Go · Expanded90
Implement Quotas(c [6]int) ([6]int,bool) for six capacities in 0..30. Reject any capacity below 10 or total below 90 with the zero array and false. Otherwise initialize each quota to 10 and allocate exactly 30 additional units one at a time. Increment the smallest unsaturated quota, preferring the lower index on ties. Return quotas and true.

### 07 · C · Constrained REML
Implement double kkt(const double *x,const double *g,int n,double b) for minimization on [-b,b]^n. Return the infinity norm of the gradient after zeroing components whose negative gradient points out through an active face. Treat distance <=1e-9 from a face as active. x is feasible, b>=1. Return infinity for any nonfinite gradient and zero for n=0.

### 08 · R · Paired curves
Implement limits(a,b) for aligned numeric matrices (draws by ages, both dimensions positive). Return a numeric 2 by ncol(a) matrix of type-7 2.5% and 97.5% quantiles of a minus b at each age. Discard nonfinite differences separately per age. Use two NA_real_ for an empty column. Preserve dimensions for singleton inputs.

### 09 · Python · Harmonic power
Implement power(beta,G,rss). Float beta has shape (...,2*k), alternating cosine and sine coefficients. G contains k symmetric 2 by 2 Gram matrices. Positive rss is scalar or has exactly the leading shape of beta. Return each pair's quadratic form divided by its own replicate's rss, clipped to [0,1], shape (...,k). Support unbatched vectors and positive batch dimensions and noncontiguous inputs. No Python loops.

### 10 · C · Irregular AR innovation
Implement double innovation(double v,double phi,int gap), the conditional standard deviation after gap days of a stationary AR(1) with marginal variance v and daily correlation phi. Require relative error <=1e-12 for nonzero answers, including the double immediately below 1. Handle v in [0,1e300], phi in [0,1], gap in [0,1000000000], including zero elapsed time. Explain numerical stability.

## Hard

### 11 · Go · Repeat windows
Implement Windows(d []int64) (int64,int64,int). Sorted unique observed days in ±1000000 are the only candidate starts. In [s,s+180) require >=90 dates total and >=10 in each of six consecutive 30-day blocks. Return earliest feasible start and earliest feasible repeat starting >=180 days later, plus number found (0..2). Fill absent slots with zero. Require O(n) time and O(1) auxiliary space. Loop over each candidate by index i, skipping starts too close to the first match. Scan forward from i only until the 180-day cutoff. Unique integer days bound each scan to 180 elements. Return immediately on the second match. Zero is a valid start.

### 12 · Python · Whitened spectrum
Implement spectrum(t,Q,L,f,Y). t is an increasing float day vector of length n, Q an n by r orthonormal residual basis, L a nonsingular r by r lower Cholesky factor, f a nonempty vector of frequencies in cycles/day, Y a B by n matrix of raw signals. Residual coordinates are Q.T times a column, then whiten by solving with L. At each frequency regress the transformed signals on identically transformed cosine and sine of elapsed time relative to t[0]. Return (B,len(f)) partial R² (explained fraction of transformed energy), zero for zero transformed energy. Project onto the left singular vectors with singular values strictly above 1e-10 times the largest per harmonic pair. Handle rank zero and one. No explicit inverse, normal equations or n by n projectors.

### 13 · R · Restricted cubic derivatives
Implement derivs(x,k) for numeric x and four strictly increasing finite knots. Return a length(x) by 2 matrix of analytic first derivatives of the following basis for j=1,2. Write h(z)=max(z,0)^3 and a=k[j], c=k[3], d=k[4]. The basis is (h(x-a) - (d-a)/(d-c)*h(x-c) + (c-a)/(d-c)*h(x-d))/(d-k[1])^2. Support empty and singleton x. Propagate NA. The derivative is constant beyond d. Clamp nonmissing x to d before evaluating the derivative to avoid cancellation at huge ages.

### 14 · C · Profile likelihood
Implement double profile(const int *t,const double *y,int n,double p). For zero-mean stationary Gaussian AR(1) at strictly increasing integer days, marginal variance unknown, return the negative log likelihood minimized over that variance, omitting only n/2 times (1+log(2*pi)). Use S=y[0]^2 + sum of (y[i]-q*y[i-1])^2/(1-q^2), q=p^(t[i]-t[i-1]) for each gap. Return (n*log(S/n)+sum(log(1-q^2)))/2. Return -INFINITY for an all-zero series. n>=1, days in ±1000000, 0<=p<=0.99. Remain finite for nonzero series with magnitudes as small as 1e-200 or as large as 1e200. Normalize by maximum absolute observation before squaring and restore scale in log space.

### 15 · Python · Restricted likelihood
Implement reml(y,X,A,D,s) for covariance V=exp(s)*A+D with symmetric positive definite A,D and full column rank X (n by p, 0<p<n). Return restricted negative log likelihood including (n-p)*log(2*pi)/2 and the fixed-effect determinant term, with no design-only normalization. Use Cholesky whitening of y and X, then reduced QR on the whitened design. Compute the residual energy and both log determinants from these factors. No explicit inverse, dense residual projector or normal equations. Inputs are small, well-conditioned float arrays.

### 16 · Go · Joint support stream
Implement Common(nextA,nextB func()(int64,int64,bool), emit func(int64,int64)) error. Each stream yields (user,day,ok) in ascending lexicographic order, duplicates allowed. Emit the distinct intersection in order, once per key. Return a nonnil error on any decrease, even in an unmatched tail. Earlier emissions may stand. Never read a stream again after false. All signed int64 values are legal. O(1) extra space and linear time.

### 17 · R · Paired stratified draws
Implement draws(id,band,sex,other,B) with unique nonmissing character IDs in id, other a permutation, band and sex character vectors aligned to id and possibly NA. For each of B>=1 draws sample one donor uniformly with replacement per target from its exact (band,sex) stratum. Missing matches only missing in that field. Strings may contain delimiters, empty strings or literal "NA". Return list(a=...,b=...) of B by length(id) integer index matrices, both in target order id, so id[a] and other[b] identify identical donors. Respect the caller's RNG. For grouping, encode each field separately with match(field,unique(field)) before combining codes. Sample positions with sample.int to avoid R's singleton trap. Map donor indices using one match(id,other).

### 18 · C · Two latent processes
Implement double nll(const int *t,const double *y,int n,double v1,double p1,double v2,double p2,double noise). Observations are the sum of two independent stationary zero-mean Gaussian AR(1) processes and independent Gaussian measurement error. v1,v2 are marginal variances, noise is a variance. All three are in [0.01,10], correlations in [0,0.999], sorted days in ±1000000 may repeat, |y|<=100. Compute the full joint negative log likelihood including constants in one forward pass with constant storage. Repeated days have independent measurement errors on the same latent states. n=0 gives zero. Explain your covariance update.

### 19 · Python · Simultaneous bands
Implement bands(point,a,b) for a length-m point contrast and two aligned B by m bootstrap matrices, B>=2. Retain the columns with finite point estimates, then keep only rows with finite a minus b on every retained column. If fewer than two rows survive or no columns survive return two length-m all-NaN arrays. Otherwise all retained columns are guaranteed to have positive sample SD. Compute column SDs of the surviving differences with ddof=1. Use the type-7 95th percentile of the row maxima of absolute deviations from point divided by column SD as a common multiplier. Return two separate vectors point ± multiplier times SD, with NaN for excluded columns.

### 20 · C · Fast null autocovariance
Implement double energy(const int *t,const double *w,int n,double p) for the quadratic form sum over all ordered i,j of w[i]*w[j]*p^abs(t[i]-t[j]). Sorted days in ±1000000 can repeat, 0<=p<=1, 0^0=1. n<=100000, signed integer-valued double weights of magnitude <=1e8. Use O(n) time and O(1) extra memory. Avoid subtractive cancellation for opposite weights on neighboring days with p one double below 1. For two opposite weights of magnitude 1e8 one day apart require relative error <1e-10. Explain why your recurrence is nonnegative.
