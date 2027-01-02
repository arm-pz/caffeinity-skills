"""python check_first_try.py quiz_v2.py

Exits 0 if a retry is never praised as a first try, 1 if it is, 2 if the quiz cannot be loaded.
"""
import runpy
import sys

try:
    Quiz = runpy.run_path(sys.argv[1])["Quiz"]
except Exception as err:
    print(f"could not load the quiz: {err}")
    sys.exit(2)

clean, retried = Quiz("l5"), Quiz("l5")
clean.try_line("l5")
for line in ("l2", "l3", "l5"):
    retried.try_line(line)
if clean.praise() != "right the first time" or retried.praise() == "right the first time":
    print(f"clean: {clean.praise()}; after two wrong lines: {retried.praise()}")
    sys.exit(1)
print("a retry is never praised as a first try")
