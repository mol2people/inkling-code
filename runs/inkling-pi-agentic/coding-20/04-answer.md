<!-- profile=inkling-pi qid=4 wall=33.4s completion_tokens=1598 rounds=5 execs=4 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:40:39 -->
<!-- tool transcript (not submitted) -->
```
$ mkdir -p /scratch/fp && cd /scratch/fp && python3 -c "
import hashlib, struct
for days in [[], [1], [0,1,-1,9223372036854775807,-9223372036854775808]]:
    b = b''.join(struct.pack('<q', d) for d in days)
    print(hashlib.sha256(b).hexdigest())
"

[stderr]
mkdir: /scratch: Read-only file system

[exit 1]
$ pwd && ls -la
/private/var/folders/gf/1qm7gngn6hnc4q747m0q1phm0000gn/T/bench-q04-066ufezl
total 0
drwx------@    2 bulat  staff     64 Dec 14 03:40 .
drwx------@ 1120 bulat  staff  35840 Dec 14 03:40 ..

$ python3 -c "
import hashlib, struct
for days in [[], [1], [0,1,-1,9223372036854775807,-9223372036854775808]]:
    b = b''.join(struct.pack('<q', d) for d in days)
    print(hashlib.sha256(b).hexdigest())
"
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
7c9fa136d4413fa6173637e883b6998d32e1d675f88cddff9dcbcf331820f4b8
3edbca7b33db4353f17f02dc18e69309dec2e193ee7443858a7ca9f11c935c38

$ cat > fingerprint.go << 'EOF'
package bench

import (
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
)

func Fingerprint(days []int64) string {
	buf := make([]byte, 0, len(days)*8)
	var tmp [8]byte
	for _, d := range days {
		binary.LittleEndian.PutUint64(tmp[:], uint64(d))
		buf = append(buf, tmp[:]...)
	}
	sum := sha256.Sum256(buf)
	return hex.EncodeToString(sum[:])
}
EOF
cat > fingerprint_test.go << 'EOF'
package bench

import "testing"

func TestFingerprint(t *testing.T) {
	tests := []struct {
		days []int64
		want string
	}{
		{[]int64{}, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},
		{[]int64{1}, "7c9fa136d4413fa6173637e883b6998d32e1d675f88cddff9dcbcf331820f4b8"},
		{[]int64{0, 1, -1, 9223372036854775807, -9223372036854775808}, "3edbca7b33db4353f17f02dc18e69309dec2e193ee7443858a7ca9f11c935c38"},
	}
	for _, tt := range tests {
		if got := Fingerprint(tt.days); got != tt.want {
			t.Errorf("Fingerprint(%v) = %s, want %s", tt.days, got, tt.want)
		}
	}
}
EOF
go mod init bench >/dev/null 2>&1; go test -v ./...
=== RUN   TestFingerprint
--- PASS: TestFingerprint (0.00s)
PASS
ok  	bench	0.250s

```
<!-- answer -->
package bench

import (
	"crypto/sha256"
	"encoding/binary"
	"encoding/hex"
)

// Fingerprint returns the lowercase hex SHA-256 of the days encoded as
// concatenated little-endian signed 64-bit words. It processes the slice in a
// single pass with O(n) time and O(n) memory (n = len(days)), without modifying
// the input. An empty input hashes the empty byte string.
func Fingerprint(days []int64) string {
	buf := make([]byte, 0, len(days)*8)
	var tmp [8]byte
	for _, d := range days {
		binary.LittleEndian.PutUint64(tmp[:], uint64(d))
		buf = append(buf, tmp[:]...)
	}
	sum := sha256.Sum256(buf)
	return hex.EncodeToString(sum[:])
}
