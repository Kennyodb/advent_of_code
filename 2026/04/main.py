import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    input = [''.join(input)]

    total_length = 0
    for barcode in input:
        print(f'> {barcode}')
        pattern = "?" * len(barcode)
        for i in range(1, len(barcode)):
            pattern = try_solve(barcode, i)
            if pattern is not None:
                break
        print("found pattern: ", pattern)
        total_length += len(pattern)

    print(total_length)

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def try_solve(barcode, pattern_length):
    pattern = ['?'] * pattern_length
    for i, char in enumerate(barcode):
        if barcode[i] == '?' or barcode[i] == pattern[i%pattern_length]:
            continue
        if pattern[i%pattern_length] != '?':
            return None
        pattern[i % pattern_length] = barcode[i]
    return ''.join(pattern)


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
