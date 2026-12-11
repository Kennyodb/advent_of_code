import re, sys, os, copy, dataclasses, time, math, itertools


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

    accs = {2026}
    for i in range(len(input)-1, -1, -1):
        new_accs = set()
        for n in accs:
            new_accs.update(reverse(n, input[i]))
        accs = new_accs
        print(len(accs))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def reverse(out, line):
    line = line.split(" ")
    number = int(line[4] if line[2] == "acc" else line[2])
    if line[3] == '+':
        acc = out - number
    else:
        acc = number - out

    if len(line) <= 5:
        return [acc]

    compare = int(line[8])
    accs = []
    if line[7] == '<':
        if acc < compare:
            accs.append(acc)
        if out >= compare:
            accs.append(out)
    else:
        if acc > compare:
            accs.append(acc)
        if out <= compare:
            accs.append(out)
    return accs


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
