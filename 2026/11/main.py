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

    accs = [2026, 2027]
    for i in range(len(input)-1, -1, -1):
        accs = reverse(accs, input[i])
        print(str(i) + " - " + str(count_coverage(accs)))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def reverse(out, line):
    line = line.split(" ")
    number = int(line[4] if line[2] == "acc" else line[2])
    if line[3] == '+':
        applied = [n - number for n in out]
    else:
        applied = [number - n + 1 for n in reversed(out)]

    if len(line) <= 5:
        return applied

    compare = int(line[8])
    if line[7] == '<':
        i_applied = round_up(bisect_left(applied, compare))
        i_out = round_down(bisect_left(out, compare))
        left = applied[:i_applied]
        right = out[i_out:]
        if len(left) > 0:
            left[-1] = min(left[-1], compare)
        if len(right) > 0:
            right[0] = max(right[0], compare)
    else:
        i_applied = round_down(bisect_right(applied, compare))
        i_out = round_up(bisect_right(out, compare))
        left = out[:i_out]
        right = applied[i_applied:]
        if len(left) > 0:
            left[-1] = min(left[-1], compare+1)
        if len(right) > 0:
            right[0] = max(right[0], compare+1)

    return merge(left, right)


def round_down(n):
    return n if n % 2 == 0 else n - 1


def round_up(n):
    return n if n % 2 == 0 else n + 1


def merge(ranges1, ranges2):
    result = []
    i = 0
    j = 0
    while i < len(ranges1) or j < len(ranges2):
        if i < len(ranges1) and (j >= len(ranges2) or ranges1[i] <= ranges2[j]):
            next_range = (ranges1[i], ranges1[i+1])
            i += 2
        else:
            next_range = (ranges2[j], ranges2[j+1])
            j += 2
        if next_range[1] > next_range[0]:
            if len(result) > 0 and next_range[0] <= result[-1]:
                result[-1] = next_range[1]
            else:
                result.append(next_range[0])
                result.append(next_range[1])
    return result


def count_coverage(ranges):
    count = 0
    for i in range(0, len(ranges), 2):
        count += ranges[i+1] - ranges[i]
    return count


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
