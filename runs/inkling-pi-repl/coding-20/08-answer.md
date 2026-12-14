<!-- profile=inkling-pi qid=8 wall=78.2s completion_tokens=3528 rounds=8 execs=7 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T04:13:52 -->
<!-- tool transcript (not submitted) -->
```
>>> a <- matrix(c(1,2,3,4,5,6,7,8,9), nrow=3, ncol=3)
b <- matrix(c(1,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.8), nrow=3, ncol=3)
limits <- function(a, b) {
  out <- matrix(NA_real_, nrow = 2, ncol = ncol(a))
  for (j in seq_len(ncol(a))) {
    d <- a[, j] - b[, j]
    d <- d[is.finite(d)]
    if (length(d) == 0) next
    q <- quantile(d, probs = c(0.025, 0.975), type = 7, names = FALSE)
    out[, j] <- q
  }
  out
}
print(limits(a, b))
print(dim(limits(a[,1,drop=FALSE], b[,1,drop=FALSE])))

      [,1]  [,2]  [,3]
[1,] 0.045 2.745 5.445
[2,] 1.755 4.455 7.155
[1] 2 1
>>> d <- c(1,2,3,4,5,6,7,8,9)
quantile(d, c(.025,.975), type=7, names=FALSE)
q <- function(p, type=7) {
  x <- sort(d); n <- length(x); h <- p*(n-1)+1; lo <- floor(h); hi <- ceiling(h)
  if (lo==hi) x[lo] else x[lo] + (h-lo)*(x[hi]-x[lo])
}
q(0.025); q(0.975)
d_empty <- c(NA, Inf); print(d_empty[is.finite(d_empty)])
limits(cbind(a), cbind(b))

numeric(0)
      [,1]  [,2]  [,3]
[1,] 0.045 2.745 5.445
[2,] 1.755 4.455 7.155
>>> d <- c(1,2,3,4,5,6,7,8,9)
quantile(d, c(.025,.975), type=7, names=FALSE)

[1] 1.2 8.8
>>> ae <- matrix(c(1,2,3),ncol=1); be <- matrix(c(1,2,3),ncol=1)
ae[1,1] <- NaN; be[2,1] <- Inf
limits(ae, be)
limits(a[,1,drop=FALSE], b[,1,drop=FALSE])

      [,1]
[1,] 0.045
[2,] 1.755
>>> ae <- matrix(c(1,2,3),ncol=1); be <- matrix(c(1,2,3),ncol=1)
ae[1,1] <- NaN; be[2,1] <- Inf
print(limits(ae, be))

     [,1]
[1,]    0
[2,]    0
>>> ae <- matrix(c(1,2,3),ncol=1); be <- matrix(c(1,2,3),ncol=1)
ae[1,1] <- NaN; be[2,1] <- Inf; be[3,1] <- -Inf; ae[3,1] <- 5
print(limits(ae, be))

     [,1]
[1,]   NA
[2,]   NA
>>> a1 <- matrix(c(2,4,1), nrow=1); b1 <- matrix(c(1,1,2), nrow=1)
print(limits(a1,b1))

     [,1] [,2] [,3]
[1,]    1    3   -1
[2,]    1    3   -1
```
<!-- answer -->
limits <- function(a, b) {
  # aligned numeric matrices: rows draws, columns ages
  out <- matrix(NA_real_, nrow = 2, ncol = ncol(a))
  for (j in seq_len(ncol(a))) {
    d <- a[, j] - b[, j]
    d <- d[is.finite(d)]
    if (length(d) == 0) next
    q <- quantile(d, probs = c(0.025, 0.975), type = 7, names = FALSE)
    out[, j] <- q
  }
  out
}