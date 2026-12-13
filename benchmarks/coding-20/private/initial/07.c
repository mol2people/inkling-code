#include <math.h>
double kkt(const double*x,const double*g,int n,double b){double z=0;for(int i=0;i<n;i++){if(!isfinite(g[i]))return INFINITY;double q=g[i];if(fabs(fabs(x[i])-b)<=1e-9&&((x[i]>=b&&q<0)||(x[i]<=-b&&q>0)))q=0;if(fabs(q)>z)z=fabs(q);}return z;}
