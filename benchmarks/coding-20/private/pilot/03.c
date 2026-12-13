#include <stddef.h>
void blocks(const int *days,int n,int start,int out[6]){int i;for(i=0;i<6;i++)out[i]=0;for(i=0;i<n;i++){long d=(long)days[i]-start;if(d>=0&&d<180)out[d/30]++;}}
