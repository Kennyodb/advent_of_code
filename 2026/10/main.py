import re, sys, os, copy, dataclasses, time, math, itertools
from collections import deque
from itertools import count


target_shelters = {}

solutions_found = [
    "RRDLLDDDDUURRDDDDRRUURRDDDDDDRR", # 31
    "DDDDRRUURUURRDRRDDLLLLDDRRRR", # 28
    "DDRDDDDRUUUUUURRDRRDRRDDLLDDRRDD", # 32
    "DDDDRRUUUURRRRRRRRDDLLDDRRRRRRDDLLLLLLDDDDDDRRUURRRRUURRDDRRDDDDLLDDRRDD", # 72
    "?" * 475 # 475
]

# 31 28 32 72 481 = 961938432 was too high
# 31 28 32 72 475 = 949939200


TEST = False
def main():
    global target_shelters, all_paths, current_solution, known_best_paths, max_depth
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

    # for i in range(0, len(input_boards)):
    #     all_distances = flood(input_boards[i], tuple(input_robots[i]))
    #     solution = all_distances.get(tuple(input_shelters[i]))
    #     print('solution ' + str(i) + ' (fwd): ' + str(solution))
    all_distances = flood(input_boards[4], tuple(input_robots[4]))
    solution4 = all_distances.get(tuple(input_shelters[4]))
    print('solution 4: ' + str(solution4))

    result = solution4
    for i, board in enumerate(input_boards):
        if i == 4:
            continue
        robots = input_robots[i]
        target_shelters = calculate_target_shelters(board, robots, input_shelters[i])
        ordered_shelters = [target_shelters.get(r) for r in robots]
        all_paths = calculate_all_shortest_paths(board, robots)
        known_best_paths = {tuple(ordered_shelters): ""}
        current_solution = None
        max_depth = len(solutions_found[i]) + 1
        solve3(board, tuple(robots), "", set())
        print("solution: " + str(len(current_solution)))
        result *= len(current_solution)

    print('result:' + str(result))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def flood(board, start):
    all_distances = {start: 0}
    queue = deque([start])
    while len(queue) > 0:
        pos = queue.popleft()
        distance = all_distances.get(pos)
        for next_pos in get_neighbour_states(board, pos):
            if not next_pos in all_distances:
                all_distances[next_pos] = distance + 1
                queue.append(next_pos)
    return all_distances


all_paths = []
current_solution = None
known_best_paths = {}
max_depth = 30

def solve3(board, robots, current_path, visited):
    global all_paths, current_solution, known_best_paths
    paths_by_robot = [all_paths[i].get(r) for i, r in enumerate(robots)]
    if True:#current_solution is not None:
        longest_remaining_path = max([len(p) for p in paths_by_robot])
        if len(current_path) + longest_remaining_path >= max_depth: #len(current_solution):
            return None
    best_path_from_here = None
    for dir in get_sorted_directions(paths_by_robot):
        next_robots = tuple([move_if_able(board, r, dir) for r in robots])
        path_from_next = known_best_paths.get(next_robots)
        if path_from_next is None and not next_robots in visited:
            visited.add(next_robots)
            path_from_next = solve3(board, next_robots, current_path + dir, visited)
            visited.remove(next_robots)
        if path_from_next is None:
            continue
        path_from_here = dir + path_from_next
        if best_path_from_here is None or len(path_from_here) < len(best_path_from_here):
            best_path_from_here = path_from_here
        solution = current_path + path_from_here
        if current_solution is None or len(current_solution) > len(solution):
            print("Found: " + solution + " (" + str(len(solution)) + ")")
            current_solution = solution
    if best_path_from_here is not None:
        known_best_paths[robots] = best_path_from_here
    return best_path_from_here


def get_sorted_directions(paths):
    # dirs = [p[0] if len(p) > 0 else '' for p in paths]
    # counts = {
    #     'U': dirs.count('U'),
    #     'D': dirs.count('D'),
    #     'L': dirs.count('L'),
    #     'R': dirs.count('R')
    # }
    weights = {
        'U': 0,
        'D': 0,
        'L': 0,
        'R': 0
    }
    paths.sort(key=lambda x: len(x))
    for i, path in enumerate(paths):
        if len(path) > 0:
            weights[path[0]] += i * len(paths)

    sorted_dirs = ['U', 'D', 'L', 'R']
    sorted_dirs.sort(key=lambda x: weights.get(x), reverse=True)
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
