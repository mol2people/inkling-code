#include <math.h>
double innovation(double v,double phi,int gap){if(!gap)return 0; if(!v)return 0;return sqrt(v*(-expm1(2.0*gap*log(phi))));}
