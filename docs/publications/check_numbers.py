"""List decimal numbers in a text source (tex/md/html) that do not appear in numbers.yaml.

    python3 docs/publications/check_numbers.py technical_report/arxiv/main.tex
Advisory: prints candidates for review; exits 0. Normalises unicode minus.
"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).parent
reg = (HERE / "numbers.yaml").read_text().replace("−", "-")
known = set(re.findall(r"-?\d+\.\d+", reg))
known |= {k.lstrip("-") for k in known}
for path in sys.argv[1:]:
    txt = pathlib.Path(path).read_text().replace("−", "-")
    for i, line in enumerate(txt.splitlines(), 1):
        for num in re.findall(r"-?\d+\.\d+", line):
            if num not in known and num.lstrip("-") not in known:
                print(f"{path}:{i}: {num}  | {line.strip()[:100]}")
