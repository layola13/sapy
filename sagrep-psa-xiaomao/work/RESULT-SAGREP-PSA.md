# sagrep psa 第一版交卷（48971/48979，2026-12-12 08:27 前）

结论：未交出能跑的 sagrep。卡点在工具链层，非实现层；对拍与八格均未跑（无二进制），不报假数。

## 已核卡点（25027，本人树 /media/vdb/xiaomao/sagrep-psa-48971，sapy 干净 clone HEAD c86dade）
1. psa release 已编出（target/release/psa，08:04；cargo-build.log Finished）。
2. 最小 hello.psa（print(40+2) 等 3 行）psa build-exe 失败 rc=1：
   发射的 hello.sla:2268 `let out = BigInt { sign: (*b).sign, mag: clone_mag(&(*b).mag) };`
   被 sla 解析器拒：found {, expected semicolon（__psa_big_unbox）。
   两条 sla 路同败：env.sh 的 PSA_SLA=target/release/sla（Rust sla，08:06 编出）
   与 /home/ctyun/sa_all/sa_plugin_sla/zig-out/bin/sla（12-03）。
   即 psa HEAD 发射面与盒上可用 sla 解析面不匹配，任何 psa 程序都编不出 exe。
3. 探针批 probes/ 已落盘（argv/os/stdin/input/exit/file/raise/rb/strmeth/bytesmeth/argparse/hello）。

## 语言/标准库缺口清单（响亮拒绝，均有探针证据）
- import sys / import os：PSA-H002 cannot import module（psa-std/os.sla 存在但未接线 splice）。
  故 sys.argv / sys.stdin / sys.exit / os.listdir 全无表面：-r 递归与 --files 无目录枚举通路。
- argparse 仅 ArgumentParser 构造接线；add_argument/parse_args 方法未接线（emit.rs 明注），
  且方法调用 kwargs 语法 PSA-P001 拒。故 argv 只能另寻通路（拟 /proc/self/cmdline，未验，因编不出）。
- open(path,"rb")：PSA-E5011 v1 只许文本 r/w/a。二进制/NUL 处理只能靠文本读后字符比较（未验）。
- input()：PSA-E1012 undefined。stdin 拟 open("/dev/stdin","r")（未验）。
- chr()：PSA-E1012 undefined；字符串 \x 转义：PSA-L009 拒。NUL 只能以 c < " " 判。
- 退出码：无 sys.exit/SystemExit 表面，grep 的 0/1/2 区分无通路（raise 形未验）。
- stderr：无 sys.stderr；拟 open("/dev/stderr","w")（未验）。

## 完成度
规格已核（sala demos/grep verify.py：21 组对拍 + 5 规格例 + 三方 7 组 + sci src -r/-l/--files + large/late-NUL；bench 八格 repeats15 对 rg）。
实现未落盘为可跑版；对拍 0 组、八格 0 格。esa 推 4761db5 仍卡执行风险检查待放行，无变化。

## 需要 muse 裁定
给 psa HEAD 配哪支 sla（路径/版本）能解析 BigInt 结构体字面量，或 psa 侧回退发射形；
在此之前 psa 段无法产出可跑 sagrep。放行/给路后即续：实现 -> verify 对拍 -> bench 八格 repeats15。
