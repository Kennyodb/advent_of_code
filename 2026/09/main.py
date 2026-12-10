import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    board = []
    for line in input:
        board.append(list(line))

    board = deduce(board)

    for row in board:
        print(''.join(row))

    print(calculate_cost(board))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def deduce(board):
    while True:
        changed = False
        for y in range(len(board)):
            for x in range(len(board[y])):
                if board[y][x] != '.':
                    continue
                opts = get_options(board, x, y)
                if len(opts) == 1:
                    board[y][x] = opts.pop()
                    changed = True
        if not changed:
            return board


def get_options(board, x, y):
    above = get_above(board, x, y)
    below = get_below(board, x, y)
    left = get_left(board, x, y)
    right = get_right(board, x, y)

    must_above = above in ['|', 'F', '7']
    must_below = below in ['|', 'L', 'J']
    must_left = left in ['-', 'F', 'L']
    must_right = right in ['-', '7', 'J']

    if must_above and must_below:
        return ['|']
    elif must_above and must_left:
        return ['J']
    elif must_above and must_right:
        return ['L']
    elif must_below and must_left:
        return ['7']
    elif must_below and must_right:
        return ['F']
    elif must_left and must_right:
        return ['-']

    can_above = must_above or above == '.'
    can_below = must_below or below == '.'
    can_left = must_left or left == '.'
    can_right = must_right or right == '.'

    options = []

    if must_above:
        if can_left:
            options.append('J')
        if can_right:
            options.append('L')
        if can_below:
            options.append('|')

    elif must_below:
        if can_left:
            options.append('7')
        if can_right:
            options.append('F')
        if can_above:
            options.append('|')

    elif must_left:
        if can_above:
            options.append('J')
        if can_below:
            options.append('7')
        if can_right:
            options.append('-')

    elif must_right:
        if can_above:
            options.append('L')
        if can_below:
            options.append('F')
        if can_left:
            options.append('-')

    else:
        if can_above and can_left:
            options.append('J')
        if can_above and can_right:
            options.append('L')
        if can_above and can_below:
            options.append('|')
        if can_below and can_left:
            options.append('7')
        if can_below and can_right:
            options.append('F')
        if can_left and can_right:
            options.append('-')

    return options


def get_above(board, x, y):
    return '#' if y <= 0 else board[y-1][x]

def get_below(board, x, y):
    return '#' if y >= len(board) - 1 else board[y+1][x]

def get_left(board, x, y):
    return '#' if x <= 0 else board[y][x-1]

def get_right(board, x, y):
    return '#' if x >= len(board[0]) - 1 else board[y][x+1]


def calculate_cost(board):
    base_cost = {
        '|': 2,
        '-': 3,
        'F': 5,
        '7': 7,
        'L': 11,
        'J': 13
    }
    cost = 0
    for y in range(len(board)):
        for x in range(len(board[y])):
            if board[y][x] in base_cost:
                cost += base_cost[board[y][x]] * (1 + 1000*x + y)
    return cost

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
