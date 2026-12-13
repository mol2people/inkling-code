package bench
func Quotas(c [6]int)([6]int,bool){var q [6]int;for i:=range c{if c[i]<0||c[i]>30{return [6]int{},false};q[i]=10};for sum(q[:])<90{j:=-1;for i:=0;i<6;i++{if q[i]<c[i]&&(j<0||q[i]<q[j]){j=i}};if j<0{return [6]int{},false};q[j]++};return q,true}
