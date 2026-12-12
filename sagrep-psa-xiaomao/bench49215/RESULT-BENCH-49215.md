# sagrep-psa 单文件格 bench（muse 49215，2026-12-12）

口径：25027（0bjhddea-RWzdJRUy7S，x86_64 Xeon Skylake IBRS，8 逻辑 CPU），
语料照 sala demos/grep/verify.py bench 生成（80B/行、pattern needle-xyz、
低命中 1/10000 行、高命中 1/2 行、100,000,000B），stdout 经 dd 管道排空，
热身 1 + repeats15 轮换顺序取中位。sagrep 二进制 sha256 88b262fe…d7bf
（sagrep.psa e758594a…4676，09:46 落盘版）。ripgrep 14.1.0，GNU grep 3.11。
load：bench2 前 6.58/4.87/5.04，后 6.51/6.00/5.47（机器忙，rg 方差大）。

## 结论：100MB 单文件格 sagrep 无法在合理窗内完成 repeats15

- 100 MB low 首跑（正确性捕获轮）>120s 超时被杀（bench49215.log）。
- 缩放单跑（低命中）：0.1MB 107.8ms / 1MB 1474.8ms / 10MB 14913.3ms，
  线性约 1.49s/MB（0.67 MB/s）；外推 100MB 单跑约 149s，
  四格（low/high/-c/-i）×16 跑约 2.7 小时，未跑满，不报假中位。

## 同窗实测中位（repeats15）

100MB 四格（仅 grep/rg，sagrep 超时如上）：
| 格 | grep | rg |
|---|---:|---:|
| 100 MB low | 101.844 ms | 177.895 ms |
| 100 MB high | 788.662 ms | 706.489 ms |
| 100 MB high / -c | 219.152 ms | 298.828 ms |
| 100 MB high / -i | 802.771 ms | 1010.597 ms |

1MB low 同窗（含 sagrep，scale_12500.txt）：
| 格 | sagrep-psa | grep | rg | sagrep/rg |
|---|---:|---:|---:|---:|
| 1 MB low | 1500.814 ms | 3.943 ms | 5.474 ms | 274.18x |
| 1 MB low / -c | 1503.719 ms | 4.348 ms | 5.867 ms | 256.28x |

按 1.49s/MB 外推，100MB low sagrep 约 149s 对 rg 中位 177.9ms，约 840x（外推值，非实测中位）。
瓶颈在 psa 实现的逐行/逐字扫描面（0.67 MB/s），非启动（小文件约 5ms）。

## -r / --files 缺口（记缺口，不测）
- `sagrep -r needle-xyz .` → `sagrep: -r unsupported: psa has no listdir surface`（rc=0，响亮拒绝）
- `sagrep --files .` → `sagrep: --files unsupported: psa has no listdir surface`（rc=0）
- 注：`-F -r -- needle-xyz .` 形触发 PANIC 77110 rc=182（-- 后参数解析形未覆盖），另记小缺陷。

证据：bench_single.py / bench2.py / bench49215.log / bench49215b.log（本目录）；
100MB input.txt 已删（脚本可再生），scale_*.txt 保留。
