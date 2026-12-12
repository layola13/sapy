#!/usr/bin/env python3
import os, statistics, subprocess, time
from pathlib import Path
ROOT=Path('/media/vdb/xiaomao/sagrep-psa-48971/bench49215')
SAG='/media/vdb/xiaomao/sagrep-psa-48971/work/sagrep'
ENV=dict(os.environ); ENV.pop('RIPGREP_CONFIG_PATH',None)
print('load before',os.getloadavg(),flush=True)
def measure(label,size,tools,args,sink,repeats=15):
    cmds={n:[*c,*args] for n,c in tools.items()}
    timings={n:[] for n in cmds}; names=list(cmds)
    for rnd in range(-1,repeats):
        off=rnd%len(names)
        for n in names[off:]+names[:off]:
            t=time.perf_counter_ns()
            r=subprocess.run(cmds[n],cwd=ROOT,env=ENV,stdout=sink,stderr=subprocess.PIPE,timeout=120)
            e=(time.perf_counter_ns()-t)/1e9
            assert r.returncode==0,(label,n,r.returncode,r.stderr[:200])
            if rnd>=0: timings[n].append(e)
    rg=statistics.median(timings['rg'])
    for n in names:
        med=statistics.median(timings[n])
        print(f'| {label} | {n} | {med*1000:.3f} ms | {size/1e6/med:.1f} MB/s | {med/rg:.2f}x rg | min {min(timings[n])*1000:.3f} max {max(timings[n])*1000:.3f} |',flush=True)
pattern=b'needle-xyz'
miss=b'0123456789 lorem ipsum dolor sit amet, consectetur adipiscing elit. 1234567890'[:79].ljust(79)+b'\n'
hit=pattern+miss[len(pattern):]
fast={'grep':['grep','-F'],'rg':['rg','-F','--color=never','--no-heading','--no-unicode']}
with subprocess.Popen(['dd','of=/dev/null','bs=1M','status=none'],stdin=subprocess.PIPE) as drain:
    sink=drain.stdin
    try:
        fn=ROOT/'input.txt'
        for label,interval in [('100 MB low',10000),('100 MB high',2)]:
            with fn.open('wb') as s:
                block=(hit+miss*(interval-1))*(10000//interval)
                for _ in range(125): s.write(block)
            assert fn.stat().st_size==100_000_000
            measure(label,100_000_000,fast,['--','needle-xyz','input.txt'],sink)
        measure('100 MB high / -c',100_000_000,fast,['-c','--','needle-xyz','input.txt'],sink)
        measure('100 MB high / -i',100_000_000,fast,['-i','--','NEEDLE-XYZ','input.txt'],sink)
        # sagrep feasible same-window: 1MB low scale file (12500 lines)
        alltools={'sagrep-psa':[SAG,'-F'],'grep':['grep','-F'],'rg':fast['rg']}
        measure('1 MB low (sagrep scale)',1_000_000,alltools,['--','needle-xyz','scale_12500.txt'],sink)
        measure('1 MB low / -c (sagrep scale)',1_000_000,alltools,['-c','--','needle-xyz','scale_12500.txt'],sink)
    finally:
        sink.close()
    assert drain.wait()==0
for args in [['-F','-r','--','needle-xyz','.'],['--files','--','.']]:
    r=subprocess.run([SAG,*args],cwd=ROOT,env=ENV,capture_output=True,timeout=30)
    print(f'probe {args}: rc={r.returncode} stdout={r.stdout[:200]!r} stderr={r.stderr[:300]!r}',flush=True)
print('load after',os.getloadavg(),flush=True)
print('BENCH2_DONE',flush=True)
