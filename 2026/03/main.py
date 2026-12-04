import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    count = 0
    for y in range(len(input)):
        for x in range(len(input[y])):
            if is_wall(input, x, y):
                # count += count_squares(input, x, y)
                count += count_rotated_squares(input, x, y)

    print(count)

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def count_squares(grid, x_min, y_min):
    count = 0
    for y_max in range(y_min + 1, len(grid)):
        x_max = x_min + y_max - y_min
        if x_max > len(grid[0]):
            break
        if is_wall(grid, x_min, y_max) and is_wall(grid, x_max, y_min) and is_wall(grid, x_max, y_max):
            count += 1
    return count


def count_rotated_squares(grid, x_min, y_min):
    count = 0
    for y_max in range(y_min + 1, len(grid)):
        for x_max in range(x_min, len(grid[y_min])):
            if not is_wall(grid, x_max, y_max):
                continue

            dx = x_max - x_min
            dy = y_max - y_min
            if is_wall(grid, x_min - dy, y_min + dx) and is_wall(grid, x_max - dy, y_max + dx):
                count += 1

    return count


def is_wall(grid, x, y):
    if x < 0 or x >= len(grid) or y < 0 or y >= len(grid[0]):
        return False
    return grid[y][x] == '#'


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
