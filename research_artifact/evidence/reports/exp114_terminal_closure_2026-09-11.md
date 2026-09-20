# EXP114 two-hour reference check and EXP113/114 closure

The frozen terminal capture validates the exact overnight source597f3c4a.
On development topology396, mixed submission213 achieves0.2992055275694845
versus public-reference native0.34348609914031825 after two scored hours:
a paired absolute improvement0.04428057157083376. At one hour the corresponding
losses are0.35097779140723206 and0.3900605842096889.

The actual schedule remained four hours. This result is a prefix diagnostic,
not full-budget qualification or an official ranking. The historical validator
also repeats the2h loss under its14400 checkpoint key; that key is not a4h
observation. Preserve those frozen bytes and use the explicit7200 horizon.

Both lanes reproduce the complete1024candidate pool and16selected starts;
runtime compatibility, numerical probes and correction-state observations pass.
EXP113 survivor retention still fails:0.41168858115460977 versus unchanged
mixed0.07199746423088715 on395 at4h. Keep submission213 unchanged.

All four exact Slurm jobs2867815/2867817/2867818/2867819 completed0:0.
44,799allocation GPU seconds charged exactly once. Successful roots removed
only after local raw retention and source/capture/terminal validation; no
remaining reservations. Main cumulative usage275.2261111111111GPUh.

Evidence: run_data/exp116/predecessor-closure.json binds the immutable terminal
capture, validated rows, cleanup intent and receipt. Raw capture lives under
run_data/exp113/prepared-repo/run_data/exp113/. No further remote polling,
cleanup or charges are needed for these jobs.
