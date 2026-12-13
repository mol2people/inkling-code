#include <math.h>
double profile(const int*t,const double*y,int n,double p){double M=0;for(int i=0;i<n;i++)if(fabs(y[i])>M)M=fabs(y[i]);if(!M)return -INFINITY;double S=y[0]/M*y[0]/M,L=0;for(int i=1;i<n;i++){double q=pow(p,t[i]-t[i-1]);double e=y[i]/M-q*y[i-1]/M;S+=e*e/(1-q*q);L+=log(1-q*q);}return (n*log(S/n)+L)/2+n*log(M);}
