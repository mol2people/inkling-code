package bench
import "fmt"
func Common(a,b func()(int64,int64,bool),emit func(int64,int64))error{ua,da,oka:=a();ub,db,okb:=b();var pa,pb int64;ha,hb:=false,false;for oka||okb{if oka&&ha&&(ua<pa||ua==pa&&da<pb){return fmt.Errorf("decrease")};if okb&&hb&&(ub<pa||ub==pa&&db<pb){return fmt.Errorf("decrease")};if !oka||!okb{if oka{pa,pb,ha=ua,da,true;ua,da,oka=a()};if okb{pb,ha=ub,hb,true;ub,db,okb=b()};continue};if ua==ub&&da==db{emit(ua,da);ua,da,oka=a();ub,db,okb=b()}else if ua<ub||(ua==ub&&da<db){ua,da,oka=a()}else{ub,db,okb=b()}};return nil}
