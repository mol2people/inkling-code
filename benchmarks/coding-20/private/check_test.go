package bench

import (
	"reflect"
	"testing"
)

func TestFingerprint(t *testing.T) {
	if Fingerprint([]int64{-1, 0, 1 << 50}) != "1941166054e7adbb347675f6b0125bf58bfdda8031f5ffa698aee4d35ef7dbe5" || Fingerprint(nil) != "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" {
		t.Fatal("digest")
	}
}
func TestQuotas(t *testing.T) {
	for _, c := range [][6]int{{9, 30, 30, 30, 30, 30}, {10, 10, 10, 10, 10, 10}} {
		if q, ok := Quotas(c); ok || q != [6]int{} {
			t.Fatal(q, ok)
		}
	}
	if q, ok := Quotas([6]int{11, 30, 30, 30, 30, 30}); !ok || q != [6]int{11, 16, 16, 16, 16, 15} {
		t.Fatal(q, ok)
	}
}
func TestWindows(t *testing.T) {
	var d []int64
	for i := int64(-200); i < 160; i++ {
		d = append(d, i)
	}
	if a, b, n := Windows(d); a != -200 || b != -20 || n != 2 {
		t.Fatal(a, b, n)
	}
	if a, b, n := Windows(d[:180]); a != -200 || b != 0 || n != 1 {
		t.Fatal(a, b, n)
	}
	if a, b, n := Windows(d[:150]); a != 0 || b != 0 || n != 0 {
		t.Fatal(a, b, n)
	}
	var sparse []int64
	for i := int64(0); i < 180; i++ {
		if i%30 < 15 {
			sparse = append(sparse, i)
		}
	}
	if a, b, n := Windows(sparse); a != 0 || b != 0 || n != 1 {
		t.Fatal(a, b, n)
	}
}
func TestCommon(t *testing.T) {
	type key = [2]int64
	stream := func(s []key) func() (int64, int64, bool) {
		i := 0
		return func() (int64, int64, bool) {
			if i == len(s) {
				i++
				return 0, 0, false
			}
			v := s[i]
			i++
			return v[0], v[1], true
		}
	}
	var got []key
	emit := func(a, b int64) { got = append(got, key{a, b}) }
	a := []key{{-1, 2}, {-1, 2}, {0, 1}, {1, 1}}
	b := []key{{-1, 2}, {-1, 2}, {1, 1}, {3, 0}}
	if err := Common(stream(a), stream(b), emit); err != nil || !reflect.DeepEqual(got, []key{{-1, 2}, {1, 1}}) {
		t.Fatal(got, err)
	}
	if Common(stream(nil), stream([]key{{3, 1}, {3, 0}}), emit) == nil {
		t.Fatal("tail decrease")
	}
}
