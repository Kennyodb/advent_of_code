import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    pattern = "roygbv"

    distance = 0
    current_pos = 0
    for char in input[0]:
        next_pos = pattern.index(char)
        if next_pos > current_pos:
            distance += next_pos - current_pos
        else:
            distance += next_pos - current_pos + len(pattern)
        current_pos = next_pos

    print(distance)

    counts = [0] * len(pattern)
    for char in input[0]:
        counts[pattern.index(char)] += 1

    remaining = counts
    distance = 0
    current_pos = 0
    while sum(remaining) > 0:
        for step in range(len(pattern), 0, -1):
            next_pos = (current_pos + step) % len(pattern)
            if remaining[next_pos] > 0:
                current_pos = next_pos
                distance += step
                remaining[next_pos] -= 1
                break

    print(distance)

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
