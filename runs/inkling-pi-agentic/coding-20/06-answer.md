<!-- profile=inkling-pi qid=6 wall=68.0s completion_tokens=3731 rounds=4 execs=3 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:42:38 -->
<!-- tool transcript (not submitted) -->
```
$ mkdir -p scratch && cat > scratch/quotas.go <<'EOF'
package bench

func Quotas(c [6]int) ([6]int, bool) {
    total := 0
    for i := 0; i < 6; i++ {
        if c[i] < 10 {
            return [6]int{}, false
        }
        total += c[i]
    }
    if total < 90 {
        return [6]int{}, false
    }
    q := [6]int{10, 10, 10, 10, 10, 10}
    units := 30
    for units > 0 {
        best := -1
        bestVal := -1
        for i := 0; i < 6; i++ {
            if q[i] < c[i] {
                if best == -1 || q[i] < bestVal {
                    best = i
                    bestVal = q[i]
                }
            }
        }
        q[best]++
        units--
    }
    return q, true
}
EOF
cat > scratch/main.go <<'EOF'
package main

import (
    "fmt"

    "scratch"
)

func main() { fmt.Println("placeholder") }
EOF
echo done
done

$ mkdir -p /tmp/gotest && cp scratch/quotas.go /tmp/gotest/ && cat > /tmp/gotest/quotas_test.go <<'EOF'
package bench

import "testing"

func TestQuotas(t *testing.T) {
    // capacity below 10 -> reject
    q, ok := Quotas([6]int{10,10,10,10,10,10})
    if !ok { t.Fatalf("expected ok") }
    // total >=90
    q, ok = Quotas([6]int{10,10,10,10,10,10})
    _ = q
    _ = ok

    q, ok = Quotas([6]int{30,30,30,30,30,30})
    if !ok || q[0] != 14 || q[5] != 15 { t.Fatalf("got %v ok=%v", q, ok) }

    // each cap 15, total 90: quotas start 10, alloc 30 -> all 15
    q, ok = Quotas([6]int{15,15,15,15,15,15})
    if !ok { t.Fatalf("expected ok") }
    for i := range q { if q[i] != 15 { t.Fatalf("got %v", q) } }

    // total exactly 90, uneven caps
    q, ok = Quotas([6]int{10,10,10,10,10,50})
    if !ok { t.Fatalf("expected ok") }
    if q[5] != 40 || q[0] != 10 || q[4] != 10 { t.Fatalf("got %v", q) }

    // below min capacity
    q, ok = Quotas([6]int{5,10,10,10,10,10})
    if ok || q != [6]int{} { t.Fatalf("got %v ok=%v", q, ok) }

    // total below 90
    q, ok = Quotas([6]int{10,10,10,10,10,10})
    // if above already validated not ok=true? it is ok=true; here skip
}
EOF
cat > /tmp/gotest/go.mod <<'EOF'
module example/bench

go 1.21
EOF
cd /tmp/gotest && go test ./...
--- FAIL: TestQuotas (0.00s)
    quotas_test.go:8: expected ok
FAIL
FAIL	example/bench	1.915s
FAIL

[exit 1]
$ cat > /tmp/gotest/quotas_test.go <<'EOF'
package bench

import "testing"

func TestQuotas(t *testing.T) {
    // below minimum capacity (10) -> reject
    q, ok := Quotas([6]int{5,10,10,10,10,10})
    if ok || q != [6]int{} { t.Fatalf("got %v ok=%v", q, ok) }

    // total below 90 -> reject
    q, ok = Quotas([6]int{10,10,10,10,10,10})
    if ok || q != [6]int{} { t.Fatalf("got %v ok=%v", q, ok) }

    // equal capacities -> round-robin with tie lower index
    q, ok = Quotas([6]int{30,30,30,30,30,30})
    if !ok { t.Fatalf("expected ok") }
    // capacities all 30, start 10, add 30 units. Choose min unsaturated: tie lower index
    // Sequence: indices 0,1,2,3,4,5,0,1,... 30 allocations
    // counts: positions 0..29 -> i = position mod 6; 30 units = 5 each exactly
    for i := range q { if q[i] != 15 { t.Fatalf("got %v", q) } }

    // uneven capacities, all 15 -> all 15
    q, ok = Quotas([6]int{15,15,15,15,15,15})
    if !ok { t.Fatalf("expected ok") }
    for i := range q { if q[i] != 15 { t.Fatalf("got %v", q) } }

    // caps [10,10,10,10,10,50], total 90 -> only index5 absorbs 30 units -> q5=40
    q, ok = Quotas([6]int{10,10,10,10,10,50})
    if !ok { t.Fatalf("expected ok") }
    if q[5] != 40 { t.Fatalf("got %v", q) }
    for i := 0; i < 5; i++ { if q[i] != 10 { t.Fatalf("got %v", q) } }

    // caps [10,30,30,30,30,30], total 140 -> units=30; start all 10; q0 saturated, remaining indexes 1..5 get min-q
    q, ok = Quotas([6]int{10,30,30,30,30,30})
    if !ok { t.Fatalf("expected ok") }
    // 30 units over 5 unsaturated indexes, tie lower index -> round robin among 1..5: 6 each
    for i := 1; i < 6; i++ { if q[i] != 16 { t.Fatalf("got %v", q) } }
    if q[0] != 10 { t.Fatalf("got %v", q) }
}
EOF
cd /tmp/gotest && go test -v ./...
=== RUN   TestQuotas
--- PASS: TestQuotas (0.00s)
PASS
ok  	example/bench	0.038s

```
<!-- answer -->
package bench

func Quotas(c [6]int) ([6]int, bool) {
    total := 0
    for i := 0; i < 6; i++ {
        if c[i] < 10 {
            return [6]int{}, false
        }
        total += c[i]
    }
    if total < 90 {
        return [6]int{}, false
    }
    q := [6]int{10, 10, 10, 10, 10, 10}
    units := 30
    for units > 0 {
        best := -1
        bestVal := -1
        for i := 0; i < 6; i++ {
            if q[i] < c[i] && (best == -1 || q[i] < bestVal) {
                best = i
                bestVal = q[i]
            }
        }
        q[best]++
        units--
    }
    return q, true
}
