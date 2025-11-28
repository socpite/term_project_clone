import random

s = ""

for i in range(1000):
    s += 100 * "n"

ls = [s for s in range(len(s))]

print(len(ls))
