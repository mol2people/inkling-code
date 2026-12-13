limits <- function(a,b){d<-a-b; out<-matrix(NA_real_,2,ncol(a));for(j in seq_len(ncol(a))){z<-d[,j];z<-z[is.finite(z)];if(length(z))out[,j]<-quantile(z,c(.025,.975),type=7,names=FALSE)};out}
