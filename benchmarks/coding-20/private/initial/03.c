#include <limits.h>
void blocks(const int *days,int n,int start,int out[6]){int i;for(i=0;i<6;i++)out[i]=0;for(i=0;i<n;i++){long long q=(long long)days[i]-start;if(q>=0&&q<180)out[q/30]++;}}
