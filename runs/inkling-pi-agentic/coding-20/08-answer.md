<!-- profile=inkling-pi qid=8 wall=118.9s completion_tokens=5774 rounds=4 execs=3 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:45:43 -->
<!-- tool transcript (not submitted) -->
```
$ which Rscript && Rscript --version
/opt/homebrew/bin/Rscript
Rscript (R) version 4.6.2 (2026-10-29)

$ cat > /tmp/test_limits.R << 'EOF'
limits <- function(a, b) {
  ncol <- ncol(a)
  out <- matrix(NA_real_, nrow = 2, ncol = ncol)
  for (j in seq_len(ncol)) {
    d <- a[, j] - b[, j]
    d <- d[is.finite(d)]
    if (length(d) == 0) {
      out[, j] <- NA_real_
    } else {
      out[, j] <- quantile(d, probs = c(0.025, 0.975), type = 7, names = FALSE)
    }
  }
  out
}
cat("simple nrow=1:\n"); print(limits(matrix(1:2, nrow=1), matrix(10:11, nrow=1)))
cat("single finite diff:\n"); print(limits(matrix(1, nrow=1), matrix(2, nrow=1)))
cat("empty col:\n"); print(limits(matrix(c(1,2,NA,Inf), nrow=2), matrix(c(1,1,NA,NA), nrow=2)))
print(limits(matrix(c(1,3,5,7), nrow=2), matrix(c(1,1,1,1), nrow=2)))
EOF
Rscript /tmp/test_limits.R
simple nrow=1:
     [,1] [,2]
[1,]   -9   -9
[2,]   -9   -9
single finite diff:
     [,1]
[1,]   -1
[2,]   -1
empty col:
      [,1] [,2]
[1,] 0.025   NA
[2,] 0.975   NA
     [,1] [,2]
[1,] 0.05 4.05
[2,] 1.95 5.95

$ cat > /tmp/more_test.R << 'EOF'
limits <- function(a, b) {
  ncol <- ncol(a)
  out <- matrix(NA_real_, nrow = 2, ncol = ncol)
  for (j in seq_len(ncol)) {
    d <- a[, j] - b[, j]
    d <- d[is.finite(d)]
    if (length(d) == 0L) { out[, j] <- NA_real_ } else {
      out[, j] <- quantile(d, probs = c(0.025, 0.975), type = 7L, names = FALSE)
    }
  }
  out
}
a <- matrix(c(Inf, -Inf, 1, NA, Inf, 5), nrow=3, ncol=2) # col1 draws: Inf,-Inf,1; col2: NA,Inf,5
b <- matrix(c(1, Inf, 1, NA, -Inf, 5), nrow=3, ncol=2)
print(limits(a,b))
cat("dim:", dim(limits(a,b)), "\n")
# known type7 quantile known from R:
print(quantile(c(1,2,3,4), c(0.025,0.975), type=7, names=FALSE))
EOF
Rscript /tmp/more_test.R
     [,1] [,2]
[1,]    0    0
[2,]    0    0
dim: 2 2 
[1] 1.075 3.925

```
<!-- answer -->
# Computes column-wise finite differences and type-7 2.5%/97.5% quantiles for each age.
# Inputs are preserved; each age column is sorted by quantile, so total work is O(ncol * nrow * log nrow).
# Empty (no finite-difference) columns receive both NA_real_ values; singleton ages keep the matrix dimension.
limits <- function(a, b) {
  ncol <- ncol(a)
  out <- matrix(NA_real_, nrow = 2, ncol = ncol)
  for (j in seq_len(ncol)) {
    d <- a[, j] - b[, j]
    d <- d[is.finite(d)]
    if (length(d) == 0L) {
      out[, j] <- NA_real_
    } else {
      out[, j] <- quantile(d, probs = c(0.025, 0.975), type = 7L, names = FALSE)
    }
  }
  out
}