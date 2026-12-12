import re, sys, os, copy, dataclasses, time, math, itertools
from sortedcontainers import SortedSet
from bisect import bisect_left, bisect_right

TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    acc = 2026
    for line in input:
        acc = exec(acc, line)
    print(acc)

    accs = SortedSet([2026])
    for i in range(len(input)-1, -1, -1):
        accs = reverse(accs, input[i])
        print(str(i) + " - " + str(len(accs)))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def reverse(out, line):
    line = line.split(" ")
    number = int(line[4] if line[2] == "acc" else line[2])
    if line[3] == '+':
        applied = [n - number for n in out]
    else:
        applied = [number - n for n in out]

    if len(line) <= 5:
        return SortedSet(applied)

    compare = int(line[8])
    if line[7] == '<':
        i_applied = bisect_left(applied, compare)
        i_out = bisect_left(out, compare)
        return SortedSet(applied[:i_applied]).update(out[i_out:])

    i_applied = bisect_right(applied, compare)
    i_out = bisect_right(out, compare)
    return SortedSet(out[:i_out]).update(applied[i_applied:])


def exec(acc, line):
    line = line.split(" ")
    if len(line) > 5:
        compare = int(line[8])
        if line[7] == '<' and acc >= compare or line[7] == '>' and acc <= compare:
            return acc
    number = int(line[4] if line[2] == "acc" else line[2])
    if line[3] == '+':
        return acc + number
    return number - acc


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
