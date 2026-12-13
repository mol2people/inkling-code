#include <math.h>
double energy(const int*t,const double*w,int n,double p){double s=0;for(int i=0;i<n;i++){double z=w[i];for(int j=0;j<n;j++)s+=z*w[j]*pow(p,fabs((double)t[i]-t[j]));}return s;}
