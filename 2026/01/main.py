import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    counts = {}
    for word in input:
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1

    sorted_counts = dict(sorted(counts.items(), key=lambda item: item[1]))

    product = 1
    for item in sorted_counts:
        product *= int(item)
        print(product)

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
