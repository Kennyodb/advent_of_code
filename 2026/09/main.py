import re, sys, os, copy, dataclasses, time, math, itertools


width = -1
height = -1
nb_traces = -1

TEST = False
def main():
    global width, height, nb_traces
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    board = []
    for line in input:
        board.append(list(line))

    height = len(board)
    width = len(board[0])
    nb_walls = sum([row.count('#') for row in board])
    nb_traces = width * height - nb_walls

    deduce(board)
    board = solve(board)

    for row in board:
        print(''.join(row))
    print(calculate_cost(board))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def solve(board):
    x, y = find_open_trace_with_fewest_options(board)
    for pick in get_options(board, x, y):
        board_copy = copy.deepcopy(board)
        board_copy[y][x] = pick
        if not deduce(board_copy):
            continue
        if not is_valid(board_copy):
            continue
        if is_full(board_copy):
            return board_copy
        result = solve(board_copy)
        if result is not None:
            return result
    return None



def find_open_trace_with_fewest_options(board):
    lowest_coords = None
    lowest_nb_options = 999
    for y in range(height):
        for x in range(width):
            if board[y][x] == '.':
                nb_options = len(get_options(board, x, y))
                if nb_options == 2:
                    return x, y
                if nb_options < lowest_nb_options:
                    lowest_coords = (x, y)
                    lowest_nb_options = nb_options
    return lowest_coords


def is_full(board):
    return not any(['.' in row for row in board])


def is_valid(board):
    visited = set()
    for y in range(height):
        for x in range(width):
            if board[y][x] in ['#', '.'] or (x, y) in visited:
                continue
            loop, closed = trace(board, x, y)
            if closed:
                return len(loop) == nb_traces
            visited.update(loop)
    return True


def trace(board, x, y):
    start = (x, y)
    loop = [start]

    bck, fwd = get_connected(board, start)

    prev = start
    current = fwd
    while get(board, current) != '.':
        loop.append(current)
        nb1, nb2 = get_connected(board, current)
        next = nb1 if nb2 == prev else nb2
        if next == start:
            return loop, True
        prev = current
        current = next

    prev = start
    current = bck
    while get(board, current) != '.':
        nb1, nb2 = get_connected(board, current)
        next = nb1 if nb2 == prev else nb2
        loop.append(next)
        prev = current
        current = next

    return loop, False


def get(board, coords):
    return board[coords[1]][coords[0]]


def get_connected(board, coord):
    x = coord[0]
    y = coord[1]
    if board[y][x] == '-':
        return (x-1, y), (x+1, y)
    if board[y][x] == 'J':
        return (x-1, y), (x, y-1)
    if board[y][x] == '7':
        return (x-1, y), (x, y+1)
    if board[y][x] == 'L':
        return (x+1, y), (x, y-1)
    if board[y][x] == 'F':
        return (x+1, y), (x, y+1)
    if board[y][x] == '|':
        return (x, y-1), (x, y+1)
    raise Exception()


def deduce(board):
    while True:
        changed = False
        for y in range(height):
            for x in range(width):
                if board[y][x] != '.':
                    continue
                opts = get_options(board, x, y)
                if len(opts) == 0:
                    return False
                if len(opts) == 1:
                    board[y][x] = opts.pop()
                    changed = True
        if not changed:
            return True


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
    return '#' if y >= height-1 else board[y+1][x]

def get_left(board, x, y):
    return '#' if x <= 0 else board[y][x-1]

def get_right(board, x, y):
    return '#' if x >= width-1 else board[y][x+1]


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
