<!-- profile=inkling-pi qid=2 wall=160.8s completion_tokens=7729 rounds=7 execs=6 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:10:01 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def rate(dq, dt):
    dq = np.asarray(dq, dtype=float)
    dt = np.asarray(dt, dtype=float)
    mask = np.isfinite(dq) & np.isfinite(dt) & (dt > 0)
    x = dt[mask]
    y = dq[mask]
    if x.size == 0:
        return float('nan')
    denom = np.dot(x, x)
    if denom == 0:
        return float('nan')
    return float(np.dot(x, y) / denom)

print(rate([1.0, 2.0, np.nan, 3.0], [0.5, 1.0, 1.0, 0.0]))  # expect (1*0.5+2*1+3*0? wait dt=0 excluded)/(0.25+1)
print(rate([1,2],[1,1]))
print(rate([1],[0]))
print(rate([np.inf],[1]))
print(rate([1e300,1e300],[1e-300,1e300]))
<text>:1:8: unexpected symbol
1: import numpy
           ^
parse(text = code)
[error raised]
>>> cat("test", 1)
test 1
>>> which Rscript || which R || which python3
<text>:1:7: unexpected symbol
1: which Rscript
          ^
parse(text = code)
[error raised]
>>> rate <- function(dq, dt) {
  dq <- as.double(dq); dt <- as.double(dt)
  mask <- is.finite(dq) & is.finite(dt) & (dt > 0)
  x <- dt[mask]; y <- dq[mask]
  if (length(x) == 0) return(NA_real_)
  denom <- sum(x * x)
  if (denom == 0 || !is.finite(denom)) return(NA_real_)
  num <- sum(x * y)
  if (!is.finite(num)) return(NA_real_)
  num / denom
}
rate(c(1.0,2.0,NA_real_,3.0), c(0.5,1.0,1.0,0.0))
rate(c(1,2), c(1,1))
rate(c(1), c(0))
rate(c(Inf), c(1))
rate(c(1e300,1e300), c(1e-300,1e300))
[1] NA
>>> cat(rate(c(1.0,2.0,NA_real_,3.0), c(0.5,1.0,1.0,0.0)), rate(c(1,2), c(1,1)), rate(c(1), c(0)), rate(c(Inf), c(1)), rate(c(1e300,1e300), c(1e-300,1e300)), sep='\n')
2
1.5
NA
NA
NA
>>> rate <- function(dq, dt) {
  dq <- as.double(dq); dt <- as.double(dt)
  keep <- is.finite(dq) & is.finite(dt) & (dt > 0)
  x <- dt[keep]; y <- dq[keep]
  if (length(x) == 0) return(NaN)
  m <- max(abs(x))
  w <- x / m
  denom <- m * sum(w * w)
  if (!is.finite(denom) || denom == 0) return(NaN)
  num <- sum(w * y)
  num / denom
}
cat(rate(c(1.0,2.0,NA_real_,3.0), c(0.5,1.0,1.0,0.0)), rate(c(1,2), c(1,1)), rate(c(1), c(0)), rate(c(Inf), c(1)), rate(c(1e300,1e300), c(1e-300,1e300)), rate(c(1,2,3), c(1,1,1)), sep='\n')
2
1.5
NaN
NaN
1
2
```
<!-- answer -->
rate <- function(dq, dt) {
  dq <- as.double(dq)
  dt <- as.double(dt)
  if (length(dq) != length(dt)) stop("dq and dt must have equal length")
  keep <- is.finite(dq) & is.finite(dt) & (dt > 0)
  x <- dt[keep]
  y <- dq[keep]
  if (!length(x)) return(NaN)
  m <- max(abs(x))
  w <- x / m
  denom <- m * sum(w * w)
  if (!is.finite(denom) || denom == 0) return(NaN)
  sum(w * y) / denom
}