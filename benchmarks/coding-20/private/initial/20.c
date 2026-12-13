#include <math.h>
double energy(const int*t,const double*w,int n,double p){long double s=0;for(int i=0;i<n;i++){s+=w[i]*w[i];for(int j=0;j<i;j++)s+=2*w[i]*w[j]*pow(p,(double)(t[i]-t[j]));}return s;}
