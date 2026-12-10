import re, sys, os, copy, dataclasses, time, math, itertools
from collections import deque

TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    input_boards = [[]]
    input_robots = [[]]
    input_shelters = [[]]
    for line in input:
        if len(line.strip()) == 0:
            input_boards.append([])
            input_robots.append([])
            input_shelters.append([])
        else:
            row = list(line)
            y = len(input_boards[-1])
            input_boards[-1].append(row)
            for x, e in enumerate(row):
                if e == '@':
                    input_robots[-1].append((x, y))
                elif e == 'S':
                    input_shelters[-1].append((x, y))

    print('boards:' + str(input_boards))
    print('robots:' + str(input_robots))
    print('shelters:' + str(input_shelters))

    result = 1
    for i, board in enumerate(input_boards):
        robots = input_robots[i]
        shelters = input_shelters[i]
        solution = solve2(board, tuple(robots), tuple(shelters))
        print(solution)
        result *= solution

    print('result:' + str(result))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def solve2(board, robots, shelters):
    states = {robots: 0}
    queue = deque([robots])
    while not shelters in states:
        state = queue.popleft()
        distance = states.get(state)
        for nb in get_neighbour_states(board, state):
            if nb not in states:
                states[nb] = distance + 1
                queue.append(nb)
    return states.get(shelters)


def get_neighbour_states(board, state):
    states = []
    for dir in ['D', 'R', 'L', 'U']:
        states.append(tuple([move_if_able(board, s, dir) for s in state]))
    return states


def move_if_able(board, pos, direction):
    x = pos[0]
    y = pos[1]
    if direction == 'U':
        return (x, y-1) if board[y-1][x] != '#' else (x, y)
    if direction == 'D':
        return (x, y+1) if board[y+1][x] != '#' else (x, y)
    if direction == 'L':
        return (x-1, y) if board[y][x-1] != '#' else (x, y)
    if direction == 'R':
        return (x+1, y) if board[y][x+1] != '#' else (x, y)
    raise Exception()


def solve(board, robots, shelters):
    traces = [get_reachable_squares(board, r) for r in robots]
    destinations = match_shelters(traces, shelters, [])
    total_distance = 0
    for i, dest in enumerate(destinations):
        total_distance += traces[i].get(dest)
    return total_distance


def match_shelters(traces, shelters, destinations):
    if len(traces) == len(destinations):
        return destinations
    for shelter in shelters:
        if shelter in destinations:
            continue
        distance = traces[len(destinations)].get(shelter)
        if distance is None:
            continue
        result = match_shelters(traces, shelters, destinations + [shelter])
        if result is not None:
            return result
    return None


def get_reachable_squares(board, start):
    reachable = {start: 0}
    queue = deque([start])
    while len(queue) > 0:
        x, y = queue.popleft()
        dist = reachable.get((x, y))
        for nb in get_walkable_neighbours(board, x, y):
            if nb not in reachable:
                reachable[nb] = dist + 1
                queue.append(nb)
    return reachable


def get_walkable_neighbours(board, x, y):
    result = []
    if board[y-1][x] != '#':
        result.append((x, y-1))
    if board[y+1][x] != '#':
        result.append((x, y+1))
    if board[y][x-1] != '#':
        result.append((x-1, y))
    if board[y][x+1] != '#':
        result.append((x+1, y))
    return result

# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
