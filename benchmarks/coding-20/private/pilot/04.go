package bench
import("crypto/sha256";"encoding/binary";"encoding/hex")
func Fingerprint(days []int64)string{h:=sha256.New();var b [8]byte;for _,d:=range days{binary.LittleEndian.PutUint64(b[:],uint64(d));h.Write(b[:])};return hex.EncodeToString(h.Sum(nil))}
