package bench
func Quotas(c [6]int)([6]int,bool){var q [6]int;sum:=0;for _,x:=range c{if x<10{return q,false};sum+=x};if sum<90{return q,false};for i:=range q{q[i]=10};for z:=0;z<30;z++{j:=-1;for i:=0;i<6;i++{if q[i]<c[i]&&(j<0||q[i]<q[j]){j=i}};if j<0{return [6]int{},false};q[j]++};return q,true}
