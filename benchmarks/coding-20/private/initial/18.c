#include <math.h>
double nll(const int*t,const double*y,int n,double v1,double p1,double v2,double p2,double noise){if(!n)return 0;double z=0;for(int i=0;i<n;i++){double var=v1+v2+noise;if(i){};z+=y[i]*y[i]/var+log(var);};return .5*z;}
