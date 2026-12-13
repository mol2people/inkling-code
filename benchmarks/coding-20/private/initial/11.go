package bench
func Windows(d []int64)(int64,int64,int){var a,b int64; c:=0;for i,s:=range d{j:=i;var q [6]int;for j<len(d)&&d[j]-s<180{q[int((d[j]-s)/30)]++;j++};ok:=j-i>=90;for _,x:=range q{ok=ok&&x>=10};if ok{if c==0{a=s;c=1}else if c==1&&s-a>=180{b=s;c=2;break}}};return a,b,c}
