package bench

// Windows returns the earliest feasible 180-day window and the earliest
// feasible repeat whose start is at least 180 days after the first start.
func Windows(d []int64) (int64, int64, int) {
	var first, second int64
	found := 0
	for i, s := range d {
		if found == 1 && s < first+180 {
			continue
		}

		total := 0
		blocks := [6]int{}
		for j := i; j < len(d) && d[j] < s+180; j++ {
			total++
			b := int((d[j] - s) / 30)
			if b >= 0 && b < 6 {
				blocks[b]++
			}
		}
		if total < 90 {
			continue
		}
		feasible := true
		for b := 0; b < 6; b++ {
			if blocks[b] < 10 {
				feasible = false
				break
			}
		}
		if !feasible {
			continue
		}
		if found == 0 {
			first = s
			found = 1
		} else {
			second = s
			return first, second, 2
		}
	}
	return first, second, found
}
