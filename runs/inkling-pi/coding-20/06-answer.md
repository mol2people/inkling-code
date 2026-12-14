<!-- profile=inkling-pi qid=6 wall=38.7s completion_tokens=1892 reasoning_tokens=1547 finish=stop max_tokens=16384 temperature=1.0 ts=2026-12-14T03:12:44 -->
<!-- reasoning trace (not submitted) -->
We need answer user. Need provide Go implementation function Quotas(c [6]int) ([6]int,bool) for six capacities in 0..30. Reject any capacity below 10 or total below 90 with zero array and false. Otherwise initialize each quota to 10 and allocate exactly 30 additional units one at a time. Increment the smallest unsaturated quota, preferring lower index on ties. Return quotas and true.

Need implement in Go. Need be careful semantics.

Quotas(c [6]int) ([6]int,bool): Inputs: six capacities in 0..30 (each 0..30). Reject any capacity below 10 or total below 90. So if any c[i] < 10 -> return zero [6]int{}, false. If total < 90 -> return zero, false. Else initialize quotas = [10 repeated 6] (total 60). Allocate exactly 30 additional units one at a time. Increment the smallest unsaturated quota, preferring lower index. "unsaturated" means quota < capacity? Likely quota < c[i]. Since total capacity >=90, and initial quotas 10 each, capacity >=10; but capacity can be 10, then quota equals capacity, saturated. Allocate 30 units; for each unit, choose smallest index? "Increment the smallest unsaturated quota, preferring the lower index on ties." Smallest unsaturated quota = among indices with quota < capacity, pick the one with smallest current quota; ties -> lowest index. Increment that quota. Repeat 30 times. Return quotas and true.

Need ensure total = 90 if total capacity >=90? Extra 30 units added to initial total 60 = 90 total quotas, provided not exceeding capacities. Since total capacity >=90, can allocate 30 without exceeding? Each quota capped by capacity; total capacity >=90 >=90 needed. But greedy may stall if smallest quota index... Actually since total capacity >=90, there are >=30 capacity slots above initial 10? Each capacity >=10, initial 10; remaining capacity per index = c[i]-10 >=0, total remaining = sum c - 60 >=30 (since total >=90). Greedy increments smallest unsaturated quota; will allocate exactly 30 units; each unit picks min quota among unsaturated; if quotas total =60+t, after 30 =90, total quota 90 <= total capacity so okay. Greedy won't stall because total remaining capacity at step t = (sum c - 60) - t >= 30 - t >0 for t<30, but greedy picks smallest quota; could stall only if all unsaturated quotas equal? No, there is at least one unsaturated since total remaining capacity >0. So fine.

Need code in Go with package bench? The prompt: "Go submissions use package bench." Probably need submit as package bench, function signature. They say "Implement Quotas(c [6]int) ([6]int,bool)". Provide code block probably.

Need implement.

Let's think edge cases: any capacity below 10 reject. Capacity 0..30; if capacity below 10 includes 0..9. total below 90 reject. Else valid.

Implementation:

func Quotas(c [6]int) ([6]int, bool) {
    var quotas [6]int
    total := 0
    for i := 0; i < 6; i++ {
        if c[i] < 10 { return quotas, false }
        total += c[i]
    }
    if total < 90 { return quotas, false }
    for i := 0; i < 6; i++ { quotas[i] = 10 }
    for n := 0; n < 30; n++ {
        best := -1
        bestVal := -1
        for i := 0; i < 6; i++ {
            if quotas[i] < c[i] {
                if best == -1 || quotas[i] < bestVal { best = i; bestVal = quotas[i] }
            }
        }
        // best must exist
        quotas[best]++
    }
    return quotas, true
}

Tie: lower index if quotas[i] < bestVal strictly, so first index with min stays if equal; yes because when equal, not less, keep existing (lower index). Good.

"smallest unsaturated quota" could mean the quota value smallest among unsaturated, i.e., pick index with minimal quota value. Yes.

Complexity: 30*6 constant.

Could precompute. Fine.

Need provide only complete function with imports or headers. For Go: package bench; no imports needed (integer only). Return quotas and bool.

Maybe explain at most three sentences: complexity constant, correctness. Need final answer with code and brief note.

Need be mindful "preserve inputs" means don't modify c? We don't.

Let's ensure the zero array return: quotas zero default.

Test example: c = [10,10,10,10,10,60] total 100. quotas start 10s. Remaining capacity 50 at index5. Greedy: min quotas all 10, unsaturated index5 only? Unsaturated quota<capacity: index0..4 quota==capacity saturated, index5 unsaturated. Increment index5 to 11... after 30 units index5=40? 10+30=40, each min unsat. yes.

c all 15: total 90, remaining 30 exactly. quotas 10 each; greedy increments min each time, ties lower index: it increments index0 first? Initial min 10 all unsaturated; best=0; increment index0 ->11. Then min =10 (index1..5) best=1 ->11. Then min 10 ... increment lowest index among quotas==10 => index2, etc. It rotates? Actually after incrementing index0 to 11, min is 10 at indices1-5, pick index1 ->11. So after first 6 allocations all are 11? Let's simulate: allocations: index0->11; index1->11; index2->11; index3->11; index4->11; index5->11; next min=11 all, pick index0->12; etc. 30 units: each unit increments smallest, so final: quotas balanced: total 90 over 6, min ~? exactly greedy 30 additions; balanced; 24 units? total quotas 90, avg 15. Not all equal necessarily.

Fine.

The final answer should include Go code. Maybe also explanation in 3 sentences. No extra. Ensure package bench maybe accepted. Provide code.

Need mention no imports. Good.
<!-- answer -->
```go
package bench

func Quotas(c [6]int) ([6]int, bool) {
	var quotas [6]int
	total := 0
	for i := 0; i < 6; i++ {
		if c[i] < 10 {
			return quotas, false
		}
		total += c[i]
	}
	if total < 90 {
		return quotas, false
	}

	for i := 0; i < 6; i++ {
		quotas[i] = 10
	}

	for n := 0; n < 30; n++ {
		best := -1
		bestVal := -1
		for i := 0; i < 6; i++ {
			if quotas[i] < c[i] && (best == -1 || quotas[i] < bestVal) {
				best = i
				bestVal = quotas[i]
			}
		}
		quotas[best]++
	}

	return quotas, true
}
```

Constant work: 30 allocation steps × 6 candidates, so O(1) with 6-slot fixed size. It returns the zero array and false for any capacity below 10 or total below 90. Invariant: quotas never exceed capacities and total quota reaches 90 (valid when total capacity ≥ 90).