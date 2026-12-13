#include <math.h>
double kkt(const double*x,const double*g,int n,double b){double m=0;for(int i=0;i<n;i++){if(!isfinite(g[i]))return INFINITY;double z=g[i];if(fabs(x[i]-b)<=1e-9&&z<0)z=0;if(fabs(x[i]+b)<=1e-9&&z>0)z=0;if(fabs(z)>m)m=fabs(z);}return m;}
