#!/bin/sh
# usage: build_psa.sh stem   (work/stem.psa -> work/stem)
set -e
cd /media/vdb/xiaomao/sagrep-psa-48971
. ./env.sh
export PATH="/home/ctyun/.local/bin:$PATH"
stem="$1"
./target/release/psa emit "work/$stem.psa" > "work/$stem.sla" 2> "work/$stem-emit.log"
/home/ctyun/sa_all/sa_plugin_sla/zig-out/bin/sla build "work/$stem.sla" --out "work/$stem.sa" > "work/$stem-zig.log" 2>&1
/media/vdb/beacon-work/sci/zig-out/bin/sa build-exe "work/$stem.sa" -o "work/$stem" > "work/$stem-sa.log" 2>&1
echo "BUILT work/$stem"
