import re, sys, os, copy, dataclasses, time, math, itertools
from collections import deque
from itertools import count


target_shelters = {}

TEST = False
def main():
    global target_shelters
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
        target_shelters = calculate_target_shelters(board, robots, input_shelters[i])
        ordered_shelters = [target_shelters.get(r) for r in robots]
        paths = calculate_all_shortest_paths(board, robots)
        solution = []
        solve3(board, tuple(robots), tuple(ordered_shelters), "", paths, set(), solution)
        result *= len(solution[0])

    print('result:' + str(result))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def solve3(board, robots, shelters, current_path, all_paths, visited, best_solution_found):
    if robots == shelters:
        if len(best_solution_found) == 0 or len(best_solution_found[0]) > len(current_path):
            print("Found: " + current_path + " (" + str(len(current_path)) + ")")
            best_solution_found.clear()
            best_solution_found.append(current_path)
        return
    paths = [all_paths[i].get(r) for i, r in enumerate(robots)]
    if len(best_solution_found) > 0:
        longest_remaining_path = max([len(p) for p in paths])
        if len(current_path) + longest_remaining_path >= len(best_solution_found[0]):
            return
    for dir in get_sorted_directions(paths):
        next_robots = tuple([move_if_able(board, r, dir) for r in robots])
        if not next_robots in visited:
            visited.add(next_robots)
            solve3(board, next_robots, shelters, current_path + dir, all_paths, visited, best_solution_found)
            visited.remove(next_robots)


def get_sorted_directions(paths):
    dirs = [p[0] if len(p) > 0 else '' for p in paths]
    counts = {
        'U': dirs.count('U'),
        'D': dirs.count('D'),
        'L': dirs.count('L'),
        'R': dirs.count('R')
    }
    sorted_dirs = ['U', 'D', 'L', 'R']
    sorted_dirs.sort(key=lambda x: counts.get(x), reverse=True)
    return sorted_dirs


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


def calculate_all_shortest_paths(board, robots):
    all_shortest_paths = []
    for i, robot in enumerate(robots):
        target = target_shelters.get(robot)
        paths = get_shortest_paths_to(board, target)
        all_shortest_paths.append(paths)
    return all_shortest_paths


def get_shortest_paths_to(board, target):
    shortest_paths = {target: ""}
    queue = deque([target])
    while len(queue) > 0:
        x, y = queue.popleft()
        path = shortest_paths.get((x, y))
        for nb in get_walkable_neighbours(board, x, y):
            if nb not in shortest_paths:
                shortest_paths[nb] = get_dir(nb, (x,y)) + path
                queue.append(nb)
    return shortest_paths


def get_dir(start, end):
    if start[0] == end[0] - 1:
        return 'R'
    if start[0] == end[0] + 1:
        return 'L'
    if start[1] == end[1] - 1:
        return 'D'
    if start[1] == end[1] + 1:
        return 'U'
    raise Exception()


def calculate_target_shelters(board, robots, shelters):
    target_shelters = {}
    traces = [get_reachable_squares(board, r) for r in robots]
    for i, trace in enumerate(traces):
        for shelter in shelters:
            if shelter in trace:
                print("Robot " + str(robots[i]) + " targets shelter " + str(shelter))
                target_shelters[robots[i]] = shelter
    return target_shelters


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
