# EXP-082 eight primary short pairs — interim

Observed September 5 at 09:33 CEST. Exact Galvani science job 2847257 remains
running; this is not terminal evidence or cleanup authorization.

All eight primary pairs across topology seeds 323–326 and optimizer seeds
82101/82102 have passed `lab.analysis.exp082.validate_pair`. The exact repeat
and conditional four-hour stage remain outstanding. Relay-minus-control mean
is +0.042264451633160366, median +0.012596218909107726, with three wins and
five harms; worst harm is +0.31875621469605253. Lower loss is better. There is
no aggregate advantage in this short comparison and no promotion decision.

Latest pair, topology326/optimizer82102: control 0.44478676473280493,
relay 0.48368393424952344, delta +0.03889716951671851. The relay produced a
new feasible incumbent during its curvature phase, but control ultimately won.
Independent trace reconstruction validated 6,291 control and 6,329 relay
evaluations, the shared prefix, source/probe identity, clocks and incumbents.

Remote and local SHA256 agree for every JSON in the latest pair:

- pair: `5fdc81b3094b3b9ebe4e054d8413bb675f555520725da8bb6cab8593675c0e98`
- prefix: `50c656a811879320d84aeebb484e34135494deebf4f0a2964af962bc74edf6d2`
- control: `e6ab85f2a4c725f532ab056e54bea6e3e81ab6b32b2dc9ee02fd6193f694effb`
- relay: `7718da4e3c5b6d1a8125871cf6d106f8a7fd42b892fc801eb8742230db7adcc9`

Raw evidence is retained below
`run_data/exp082/mlcloud/exp082-e1-20260904-183437-66be56ae/science-evidence/raw/short/`;
the latest independent result is `science-evidence/eighth_pair_validation.json`.
Frozen scientific source remains
`66be56aec36fc147cc37e58849a2bab13d21888adc9c654da0fabc8def7dfc1b`.

Separately, EXP-084 job2847606 remains running. Its topology341 random arm
validated at loss0.6280265936465961 over10,722 evaluations, with best attained
at3549.7842712402344 seconds. Remote/local raw SHA256 is
`ad0a1ea51b7807c8f842c0764ae73739ee967717f20541218be916835333b501`.
Without the matching control and corpus rows, this does not establish a paired
result. No deployed source, submission or cloud resource was changed.


## Exact repeat, validated at11:12CEST

The ninth short pair, topology323/optimizer82101/replicate1, independently
validates at control0.6803658959640242 and relay0.7552469673006533,
delta+0.07488107133662913. The original delta was-0.10091872066288565:
the outcome reverses. Keep this repeat separate from the eight primary pairs.
All four raw JSON hashes match remote bytes; pair SHA256 is
`d9b3d3c771ab1ab77b207a3a762fb7079bed907e37c0d5aecaf89def48c7a680`.
Independent output is `science-evidence/repeat_validation.json`. The first full
pair directory and completed short summary are timestamped around10:24CEST.
Job2847257 continues its frozen three-pair four-hour stage. No gate is changed.
