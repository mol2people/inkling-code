#include <math.h>
double profile(const int*t,const double*y,int n,double p){long double ss=0,scale=0;for(int i=0;i<n;i++){long double z=y[i];if(i){double q=pow(p,t[i]-t[i-1]);z-=q*y[i-1];z*=sqrtl(1-q*q);}else z*=sqrtl(1-p*p);ss+=z*z;scale=fmaxl(scale,fabsl(z));}if(!ss)return -INFINITY;return n*.5*log((double)(ss/n));}
