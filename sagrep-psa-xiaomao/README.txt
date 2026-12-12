sagrep-psa xiaomao package (muse 49265, 2026-12-12)
source: work/sagrep.psa (09:46版, sha in RESULT-BENCH-49215.md)
build: work/build_psa.sh sagrep (needs psa emit + sla + sa, paths in env.sh, 25027口径)
verify: work/RESULT-SAGREP-PSA.md, work/verify49151/, bench49215/RESULT-BENCH-49215.md
hotspot probes for 49223: work/hotprobe.psa work/hotprobe2.psa work/probe49223.psa(if present)
excluded: corpus scale_*.txt, binaries, .sa/.sla/.o, caches, bin.dat
known: 1MB low 1500.8ms 274x rg; whole-block find 1MB ~608ms; -F -r -- PANIC77110 eprint pipe issue, fix /proc/self/fd/2 w pending
