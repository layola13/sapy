# psa runtime find/split/count root fix (muse 49306, 2026-12-12)
Venue 25027, base c86dade, corpus scale_12500.txt 1,000,000B.
Root cause: emitted runtime scanned via __psa_str_match_at ->
__psa_bytes_get_h once per byte; each get is a Box::from_raw/
into_raw round-trip function call, flooring 1MB scans at
90-190ms (PROBE-49223.md).
Fix (crates/psa-cli/src/emit.rs DYN_RUNTIME): bulk helpers
__psa_bytes_find_h/__psa_bytes_count_h/__psa_bytes_sub_h/
__psa_bytes_cp_of_h run the whole loop inside one Box borrow,
indexing the Vec directly. find/count/contains/split(sep)/
sub_bytes/cp_of_byte now route through them. No memchr-class
host primitive exists in sa_std/sla_std (grepped), so the
bulk loop is the runtime-layer fix.
Correctness: bench/strfix_test49306.psa 19 lines byte-identical
to CPython (find/count/contains/split edges, empty needle/sep
parts, overlap, whitespace split, UTF-8 cp index).
cargo test --release -p psa-cli: 17 passed.
Bench bench/bench49306.psa, 20 iterations in-process, wall
3 runs, base (read+startup, NONE) 30-50ms:
FINDMISS 140-160ms total (~6ms/op, was 124-147ms/op)
COUNTPAT 170-190ms total (~7ms/op, was 102-150ms/op)
CONTAINS 130-140ms total (~5ms/op)
SPLITPAT 260-300ms total (~12ms/op, was 131-175ms/op)
SPLITNL 380-410ms total (~18ms/op, was 182-197ms/op)
Single-shot probe49223 whole process now 40-80ms incl.
30-40ms file read; read path is the next floor, out of
this segment scope. LOWER/REPLACE unchanged (per-byte push).
