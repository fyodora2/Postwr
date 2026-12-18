"""Append sentences to prose paragraphs found by prefix: python3 -I code/extend.py FILE  (reads JSON {prefix: text} from stdin)"""
import sys, json
f = sys.argv[1]
add = json.load(sys.stdin)
b = open(f, encoding="utf8").read().split("\n\n")
n = 0
for i, x in enumerate(b):
    for k, v in add.items():
        if x.startswith(k):
            b[i] = x.rstrip() + " " + v; n += 1
open(f, "w", encoding="utf8").write("\n\n".join(b))
print("extended", n, "of", len(add))
