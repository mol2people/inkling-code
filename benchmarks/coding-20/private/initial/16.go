package bench
import "fmt"
func Common(a,b func()(int64,int64,bool),emit func(int64,int64))error{ua,da,oka:=a();ub,db,okb:=b();var pa,pd int64;for oka||okb{if oka&&(pa>ua||(pa==ua&&pd>da)){return fmt.Errorf("decrease")};if okb&&(pb(ub,db,pa,pd)){return fmt.Errorf("decrease")};if oka&&okb{if ua==ub&&da==db{emit(ua,da);pa,pd=ua,da;ua,da,oka=a();ub,db,okb=b()}else if ua<ub||(ua==ub&&da<db){pa,pd=ua,da;ua,da,oka=a()}else{ub,db,okb=b()}}else if oka{pa,pd=ua,da;ua,da,oka=a()}else{ub,db,okb=b()}};return nil}
func pb(u,d,p,q int64)bool{return u<p||(u==p&&d<q)}
