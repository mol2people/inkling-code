rate <- function(dq,dt) { z <- is.finite(dq)&is.finite(dt)&dt>0; if(!any(z)) return(NaN); sum(dq[z]*dt[z])/sum(dt[z]^2) }
