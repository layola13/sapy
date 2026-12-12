#!/usr/bin/env python3
# Single-file cells mirroring sala demos/grep/verify.py bench(): 100MB low/high/-c/-i,
# warmup 1 + repeats 15, rotated order, stdout drained via dd pipe, median + wall/rg.
import os, platform, statistics, subprocess, time
from pathlib import Path
ROOT = Path('/media/vdb/xiaomao/sagrep-psa-48971/bench49215')
SAG = '/media/vdb/xiaomao/sagrep-psa-48971/work/sagrep'
RG = ['rg', '-F', '--color=never', '--no-heading', '--no-unicode']
ENV = dict(os.environ); ENV.pop('RIPGREP_CONFIG_PATH', None)
REPEATS = 15
tools = {'sagrep-psa': [SAG, '-F'], 'grep': ['grep', '-F'], 'rg': RG}
for t in ('grep', 'rg'):
    print(subprocess.run([t, '--version'], capture_output=True, env=ENV).stdout.decode().splitlines()[0], flush=True)
cpu = next(l.split(':',1)[1].strip() for l in Path('/proc/cpuinfo').read_text().splitlines() if l.startswith('model name'))
print(f'{platform.machine()} {cpu}, {os.cpu_count()} logical CPUs, affinity {len(os.sched_getaffinity(0))}', flush=True)
print(f'load before: {os.getloadavg()}', flush=True)
pattern = b'needle-xyz'
miss = b'0123456789 lorem ipsum dolor sit amet, consectetur adipiscing elit. 1234567890'[:79].ljust(79) + b'\n'
hit = pattern + miss[len(pattern):]
results = {}
def measure(label, size, arguments, sink):
    commands = {name: [*cmd, *arguments] for name, cmd in tools.items()}
    # correctness: stdout byte-compare sagrep vs rg once (captured, not timed)
    outs = {}
    for name in ('sagrep-psa', 'rg', 'grep'):
        r = subprocess.run(commands[name], cwd=ROOT, env=ENV, capture_output=True, timeout=120)
        outs[name] = (r.returncode, len(r.stdout), r.stderr[:120])
        Path(ROOT / f'out-{label.replace(" ","_").replace("/","")}-{name}.bin').write_bytes(r.stdout)
    same = Path(ROOT / f'out-{label.replace(" ","_").replace("/","")}-sagrep-psa.bin').read_bytes() == Path(ROOT / f'out-{label.replace(" ","_").replace("/","")}-rg.bin').read_bytes()
    print(f'{label}: correctness sagrep==rg stdout: {same}; rc/len/err={outs}', flush=True)
    timings = {name: [] for name in commands}
    names = list(commands)
    for round_no in range(-1, REPEATS):
        offset = round_no % len(names)
        for name in names[offset:] + names[:offset]:
            start = time.perf_counter_ns()
            r = subprocess.run(commands[name], cwd=ROOT, env=ENV, stdout=sink, stderr=subprocess.PIPE, timeout=120)
            elapsed = (time.perf_counter_ns() - start) / 1e9
            if r.returncode != 0:
                print(f'{label} / {name}: exit {r.returncode} {r.stderr[:120]!r}', flush=True)
                timings[name] = None; continue
            if round_no >= 0:
                timings[name].append(elapsed)
    rg_time = statistics.median(timings['rg'])
    for name in names:
        med = statistics.median(timings[name])
        results[(label, name)] = (med, timings[name])
        print(f'| {label} | {name} | {med*1000:.3f} | {size/1e6/med:.1f} | {med/rg_time:.2f}x | min {min(timings[name])*1000:.3f} max {max(timings[name])*1000:.3f} |', flush=True)
with subprocess.Popen(['dd', 'of=/dev/null', 'bs=1M', 'status=none'], stdin=subprocess.PIPE) as drain:
    sink = drain.stdin
    try:
        filename = ROOT / 'input.txt'
        for label, interval in [('100 MB low', 10000), ('100 MB high', 2)]:
            with filename.open('wb') as stream:
                block = (hit + miss * (interval - 1)) * (10000 // interval)
                for _ in range(125):
                    stream.write(block)
            assert filename.stat().st_size == 100_000_000
            measure(label, 100_000_000, ['--', pattern.decode(), filename.name], sink)
        measure('100 MB high / -c', 100_000_000, ['-c', '--', pattern.decode(), filename.name], sink)
        measure('100 MB high / -i', 100_000_000, ['-i', '--', pattern.decode().upper(), filename.name], sink)
    finally:
        sink.close()
    assert drain.wait() == 0
print(f'load after: {os.getloadavg()}', flush=True)
# -r gap evidence
r = subprocess.run([SAG, '-F', '-r', '--', 'needle-xyz', '.'], cwd=ROOT, env=ENV, capture_output=True, timeout=30)
print(f'-r probe: rc={r.returncode} stdout={r.stdout[:200]!r} stderr={r.stderr[:300]!r}', flush=True)
r = subprocess.run([SAG, '--files', '--', '.'], cwd=ROOT, env=ENV, capture_output=True, timeout=30)
print(f'--files probe: rc={r.returncode} stdout={r.stdout[:200]!r} stderr={r.stderr[:300]!r}', flush=True)
print('BENCH_DONE', flush=True)
