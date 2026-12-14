# 14g screen scorecard — two quants × blind/check-tool (complete)

Four arms, identical settings (agentic, 10 rounds, REPL, 900 s/q, temp 1.0, n=1 per cell).
All grades from the private checkers against the code after `<!-- answer -->`
(`grade_check.py`); ud-14g-ck grades complete as of 2026-12-14 ~16:00.

**Wording confound — read before comparing blind vs ck.** The blind arms
(apex-14g 04:35, ud-14g 13:13) ran before the five prompt fixes
(`ac104c7` 14:09); both ck arms ran after. The fixes state, explicitly:
c20 q01 "return a tuple", ts2 q01 scatter layout, ts2 q03 the
`(diff, lo, hi, nb)` signature, ts2 q14 "either increasing or decreasing",
ts2 q06 sex filter. Checkers unchanged throughout.

## Pass matrix

| suite | apex blind | apex ck | ud blind | ud ck |
|---|---|---|---|---|
| coding-20 (6) | 4/6 | **6/6** | 5/6 | **6/6** |
| testset2 (15) | 11/15 | **14/15** | 4/5 (q06+ not run) | **14/15** |
| **total (21)** | **15/21** | **20/21** | incomplete | **20/21** |

Both ck arms score 20/21 with **disjoint** failure sets: apex-ck fails only
ts2 q09, ud-ck fails only ts2 q11.

## Failure attribution

| failure | apex blind | class | fix applied 14:09? |
|---|---|---|---|
| c20 q01 list-vs-tuple | FAIL (ud blind too) | spec-reading | **yes** → PASS in both ck arms |
| ts2 q01 concat-vs-scatter | FAIL (ud blind PASSed it) | spec ambiguity | **yes** → PASS in ck |
| ts2 q03 dropped `diff` | FAIL (ud blind too) | spec-reading | **yes** → PASS in both ck arms |
| ts2 q11 dropped `phi2` param | FAIL | interface | no |
| ts2 q14 ascending-only span guard | FAIL | orientation edge | **yes** → PASS in ck |
| c20 q15 REML sign flip | FAIL (ud blind PASSed) | numerics, masked by correlated self-oracle | no |
| ts2 q09 dense conditioning (ck only) | PASS blind | **numerics**: 8e-5 rel err vs 1e-6 contract at the pin case; structurally unreachable via dense cancellation; 908 s, 38k tok, checks=0 | n/a |
| ts2 q11 memory contract (ud-ck only) | — | **resources**: values correct (rtol 1e-10 cases passed); peak allocation 98.5 MB vs 60 MB budget (512-row blocks × 3 block×n temporaries); n=6000 case | n/a |

Attribution of the apex blind→ck delta (+5 questions):
- **4 of 5 flips are the wording fixes**, deterministic in mechanism (each fix
  states the exact thing the blind run got wrong): c20 q01, ts2 q01, q03, q14.
- **2 unconfounded flips**: c20 q15 (sign), ts2 q11 (signature) — single
  samples at temp 1.0, i.e. sampling variance.
- **1 reverse flip**: ts2 q09 (blind PASS → ck FAIL; budget exhaustion).
- The check tool itself: 8 calls across the apex-ck arm, all PASS on
  already-correct code; 2 calls in ud-ck coding-20, also PASS-only. Zero
  check-driven corrections anywhere. The tool as deployed measured
  confirmation behavior, not recovery.

## Cost (completion tokens, sum / wall, sum)

| arm | coding-20 | testset2 |
|---|---|---|
| apex blind | 46.9k / 985 s | 158.9k / 2,958 s |
| apex ck | 41.5k / 843 s (−12%) | 139.8k / 2,745 s (−12%) |
| ud blind | 36.3k / 792 s | (01–05 only) 48.2k / 943 s |
| **ud ck** | **30.2k / 586 s** (−27% vs apex ck) | **107.7k / 2,070 s** (−23% vs apex ck) |

## Quant verdict (bounded)

- On coding-20 (the only complete same-wording 4-arm cell): both quants reach
  6/6 with the tool; UD is ~25–27% cheaper and never lost a head-to-head.
- On the ck arms over all 21 questions the two quants tie at 20/21 with
  different single failures (apex: numerics; ud: memory contract) — no
  capability difference resolvable at n=1.
- Blind ud testset2 q06–15 was never run (abandoned at q06), so the blind
  quant comparison stays incomplete; running it blind now would mix wordings.
- Both quants share c20 q01 and ts2 q03 blind failures verbatim → base-model
  spec-reading habits, not quant damage.

## Open decisions

1. Symmetric re-run of the 5 fixed questions blind (`--force`: ts2 01/03/06/14
   + c20 01) to complete the blind arms under fixed wording.
2. ud-14g blind ts2 q06–15 (same wording-mix caveat).
3. If the check tool is to be measured rather than deployed: force one
   pre-submit check (auto-check on submit, one resubmission allowed).
