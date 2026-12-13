package bench
func Windows(d []int64)(int64,int64,int){best,rep:=int64(0),int64(0);found:=0;for _,s:=range d{if feasible(d,s){if found==0{best=s;found=1}else if s>=best+180&&rep==0{rep=s;found=2}}};return best,rep,found}
func feasible(d []int64,s int64)bool{j:=0;for j<len(d)&&d[j]<s{j++};k:=j;cnt:=[6]int{};for k<len(d)&&d[k]<s+180{if d[k]>=s{cnt[int((d[k]-s)/30)]++};k++};for _,x:=range cnt{if x<10{return false}};return k-j>=90}
