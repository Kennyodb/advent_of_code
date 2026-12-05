import re, sys, os, copy, dataclasses, time, math, itertools
from collections import deque

TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    buttons = [s[1:-1] for s in input[0].split(' ')]
    print(buttons)

    reachable = set()
    queue = deque("0")
    while len(queue) > 0:
        number = queue.popleft()
        for button in buttons:
            next = int(apply_safely(number, button))
            if not next in reachable:
                reachable.add(next)
                queue.append(str(next))
    print(sum(reachable))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def apply_safely(number, button):
    applied = apply(number, button)
    return applied if len(applied) <= 4 else number


def apply(number, button):
    if button == "bksp":
        if len(number) == 1:
            return "0"
        return number[0:-1]
    if button == "oct":
        return oct(int(number))[2:]
    if button[0] == '*':
        return str(int(number) * int(button[1:]))
    if button[0] == '/':
        return str(int(int(number) / int(button[1:])))
    if "->" in button:
        replace = button.split("->")
        return number.replace(replace[0], replace[1])
    return number + button



# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
