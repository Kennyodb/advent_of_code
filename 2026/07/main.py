import re, sys, os, copy, dataclasses, time, math, itertools
from collections import deque

from pip._internal import locations

TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    # print('input:')
    # print(input)

    locations = {}
    todo = []
    for line in input:
        line = line.split(" ")
        if line[2] == "at":
            locations[line[0]] = parse_coords(line[3])
        else:
            todo.append(line)

    print("Known from start:")
    for l in locations.items():
        print(l[0] + " = " + str(l[1]))
    print()

    todo = prune_disconnected_lines(todo)

    while len(todo) > 0:
        next_todo = try_solve(todo, locations)
        if len(next_todo) == len(todo):
            print("!!! DEAD END !!!")
            print()
            break
        todo = next_todo

    while True:
        new_todo = reduce_duplicates(todo, locations)
        new_todo = try_solve(new_todo, locations)
        new_todo = prune_dead_ends(new_todo, locations)
        if len(new_todo) == len(todo):
            break
        todo = new_todo
    print()

    todo = sort_lines(todo)
    while True:
        changed = collapse_chains(todo)
        new_todo = reduce_duplicates(todo, locations)
        new_todo = try_solve(new_todo, locations)
        new_todo = prune_dead_ends(new_todo, locations)
        if not changed and len(new_todo) == len(todo):
            break
        todo = new_todo
    print()

    relative_poses = build_relative_poses(todo)
    for poses in relative_poses.items():
        for pose in poses[1].items():
            derived_line = poses[0] + " is " + str(pose[1]) + " from " + pose[0]
            if derived_line.split(" ") not in todo:
                print("Adding derived line: " + derived_line)
                todo.append(derived_line.split(" "))

    todo = sort_lines(todo)
    while True:
        changed = collapse_chains(todo)
        new_todo = reduce_duplicates(todo, locations)
        new_todo = try_solve(new_todo, locations)
        new_todo = prune_dead_ends(new_todo, locations)
        if not changed and len(new_todo) == len(todo):
            break
        todo = new_todo
    print()

    todo += find_derived_betweens(todo, relative_poses)

    todo = sort_lines(todo)
    while True:
        changed = collapse_chains(todo)
        new_todo = reduce_duplicates(todo, locations)
        new_todo = try_solve(new_todo, locations)
        new_todo = prune_dead_ends(new_todo, locations)
        if not changed and len(new_todo) == len(todo):
            break
        todo = new_todo
    print()

    # list_connected(["X"], todo, locations)

    print(str(len(todo)) + " unsolved:")
    # for line in todo:
    #     if line[3] == "from":
    #         print(line)
    # for line in todo:
    #     if line[2] == "between":
    #         print(line)

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def find_derived_betweens(lines, relative_poses):
    derived_lines = []
    for line in lines:
        if line[2] == "between":
            id1 = line[0]
            id2 = line[3]
            id3 = line[5]
            poses1 = relative_poses[id1]
            poses2 = relative_poses[id2]
            poses3 = relative_poses[id3]
            for pose in find_shared_poses(poses1, poses2):
                for derived_id in find_between_mid_edge(pose[1][0], pose[1][1], lines):
                    raise Exception("Implement this.")
            for pose in find_shared_poses(poses1, poses3):
                for derived_id in find_between_mid_edge(pose[1][0], pose[1][1], lines):
                    raise Exception("Implement this.")
            for pose in find_shared_poses(poses2, poses3).items():
                for derived_id in find_between_edge_edge(pose[1][0], pose[1][1], lines):
                    derived_line = derived_id + " is " + invert(pose[0]) + " from " + id1
                    print("derived line from betweens: " + derived_line)
                    derived_lines.append(derived_line.split(" "))

    return derived_lines


def find_between_mid_edge(mid, edge, lines):
    result = []
    for line in lines:
        if line[0] == mid and line[2] == "between":
            if line[3] == edge:
                result.append(line[5])
            elif line[5] == edge:
                result.append(line[3])
    return result


def find_between_edge_edge(edge1, edge2, lines):
    result = []
    for line in lines:
        if line[2] == "between" and \
                (line[3] == edge1 and line[5] == edge2 or line[3] == edge2 and line[5] == edge1):
            result.append(line[0])
    return result


def find_shared_poses(l1, l2):
    result = {}
    for p1 in l1.items():
        for p2 in l2.items():
            if p1[1] == p2[1]:
                result[p1[1]] = [p1[0], p2[0]]
    return result


def build_relative_poses(lines):

    direct_connections = {}
    for id in get_all_ids(lines):
        direct_connections[id] = get_direct_connections(id, lines)

    all_connections = {}
    for id in get_all_ids(lines):
        connections = copy.deepcopy(direct_connections[id])
        queue = deque(direct_connections[id].keys())
        while len(queue) > 0:
            next_id = queue.popleft()
            for conn in direct_connections[next_id].items():
                if conn[0] not in connections:
                    connections[conn[0]] = sum(connections.get(next_id), conn[1])
                    queue.append(conn[0])

        if id in connections:
            connections.pop(id)
        all_connections[id] = connections

    return all_connections


def get_all_ids(lines):
    ids = set()
    for line in lines:
        for id in get_ids(line):
            ids.add(id)
    return ids


def get_direct_connections(id, lines):
    result = {}
    for line in lines:
        if line[3] == "from":
            if line[0] == id:
                result[line[4]] = line[2]
            elif line[4] == id:
                result[line[0]] = invert(line[2])
    return result


def list_connected(ids, lines, locations, depth=1):
    if depth >= 10:
        return
    next_ids = set()
    to_print = set()
    for id in ids:
        for line in find_all(id, lines):
            cp = copy.deepcopy(line)
            for i in range(len(cp)):
                if cp[i] in locations:
                    cp[i] = locations[cp[i]]
            to_print.add(" ".join([str(x) for x in cp]))
            for n in get_ids(cp):
                if n != id:
                    next_ids.add(n)
    for p in to_print:
        print(p)
    print()
    list_connected(next_ids, lines, locations, depth+1)


def find_all(id, lines):
    result = []
    for line in lines:
        if id in get_ids(line):
            result.append(line)
    return result


def sort_lines(lines):
    for line in lines:
        if line[3] == "from":
            if line[0] > line[4]:
                temp = line[0]
                line[0] = line[4]
                line[4] = temp
                line[2] = invert(line[2])
    return lines


def collapse_chains(lines):
    changed = False
    for i in range(len(lines)):
        for j in range(i+1, len(lines)):
            line1 = lines[i]
            line2 = lines[j]
            if line1[3] == "from" and line2[3] == "from":
                if line1[0] == line2[4]:
                    print("Referring " + str(line2) + " to base off " + line1[4])
                    line2[4] = line1[4]
                    line2[2] = sum(line1[2], line2[2])
                    changed = True
                elif line2[0] == line1[4]:
                    print("Referring " + str(line1) + " to base off " + line2[4])
                    line1[4] = line2[4]
                    line1[2] = sum(line1[2], line2[2])
                    changed = True
    return changed


def sum(coords1, coords2):
    c1 = parse_coords(coords1)
    c2 = parse_coords(coords2)
    return coords_to_string(c1[0] + c2[0], c1[1] + c2[1])


def prune_dead_ends(lines, solved_ids):
    counts = {}
    for line in lines:
        for id in get_ids(line):
            counts.setdefault(id, []).append(line)

    lines = copy.deepcopy(lines)
    for id, id_lines in counts.items():
        if id != "X" and len(id_lines) == 1 and not id in solved_ids:
            print("Pruning line: " + str(id_lines[0]))
            if id_lines[0] in lines:
                lines.remove(id_lines[0])
    return lines


def reduce_duplicates(lines, locations):
    for i in range(len(lines)):
        for j in range(i+1, len(lines)):
            to_replace = reduce(lines[i], lines[j])
            if to_replace is not None:
                if to_replace[0] in locations:
                    print(to_replace[1] + " is now also known - duplicate of " + to_replace[0])
                    locations[to_replace[1]] = locations[to_replace[0]]
                return replace_all(lines, to_replace[0], to_replace[1])
    return lines


def reduce(line1, line2):
    result = None
    if line1[2] == "between" and line2[2] == "between":
        ids1 = get_ids(line1)
        ids2 = get_ids(line2)
        if ids1[1] == ids2[1] and ids1[2] == ids2[2] or ids1[1] == ids2[2] and ids1[2] == ids2[1]:
            result = ids1[0], ids2[0]
        elif ids1[0] == ids2[0]:
            if ids1[1] == ids2[1]:
                result = ids1[2], ids2[2]
            if ids1[2] == ids2[2]:
                result = ids1[1], ids2[1]
            if ids1[1] == ids2[2]:
                result = ids1[2], ids2[1]
            if ids1[2] == ids2[1]:
                result = ids1[1], ids2[2]

    if line1[3] == "from" and line2[3] == "from":
        if line1[2] == line2[2]:
            if line1[0] == line2[0]:
                result = line1[4], line2[4]
            if line1[4] == line2[4]:
                result = line1[0], line2[0]

    if result is not None and result[0] == "X":
        return result[1], result[0]
    return result


def invert(coords):
    c = coords.index(',')
    result = "-" if coords[0] == '+' else "+"
    result += coords[1:c+1]
    result += "-" if coords[c+1] == '+' else "+"
    result += coords[c+2:]
    return result


def replace_all(lines, id_from, id_to, element_from = None, element_to = None):
    new_lines = []
    altered_lines = []
    for line in lines:
        changed = False
        for i in range(len(line)):
            if line[i] == id_from:
                line[i] = id_to
                changed = True
            if line[i] == element_from:
                line[i] = element_to
                changed = True
        if changed:
            altered_lines.append(line)
        else:
            new_lines.append(line)

    for altered_line in altered_lines:
        add_if_not_duplicate(altered_line, new_lines)

    return new_lines


def add_if_not_duplicate(line, lines):
    if has_duplicate(line, lines):
        print(str(line) + " is now a duplicate - leaving out")
    else:
        lines.append(line)


def has_duplicate(line, lines):
    ids = get_ids(line)
    for other in lines:
        other_ids = get_ids(other)
        if ids == other_ids:
            return True
        if len(ids) == 3 and [ids[0], ids[2], ids[1]] == other_ids:
            return True
    return False


def prune_disconnected_lines(lines):
    relevant_ids = set("X")
    queue = deque("X")
    while len(queue) > 0:
        id = queue.popleft()
        for line in lines:
            ids = get_ids(line)
            if id in ids:
                for other in ids:
                    if other not in relevant_ids:
                        relevant_ids.add(other)
                        queue.append(other)

    all_ids = set([item for line in lines for item in get_ids(line)])
    print(str(len(relevant_ids)) + " of " + str(len(all_ids)) + " are relevant.")

    relevant_lines = []
    for line in lines:
        ids = get_ids(line)
        for id in ids:
            if id in relevant_ids:
                relevant_lines.append(line)
                break

    print("Stripped " + str(len(lines) - len(relevant_lines)) + " irrelevant lines.")
    print()
    return relevant_lines


def get_ids(line):
    if line[3] == "from":
        return [line[0], line[4]]
    if line[2] == "between":
        return [line[0], line[3], line[5]]
    return []


def try_solve(lines, locations):
    remaining_lines = []
    for line in lines:
        solution = try_solve_line(line, locations)
        if solution is not None:
            locations[solution[0]] = solution[1]
            print("solved: " + solution[0] + " = " + str(solution[1]))
        else:
            remaining_lines.append(line)
    return remaining_lines


def try_solve_line(line, locations):
    if line[3] == "from":
        p1 = locations.get(line[0])
        p2 = locations.get(line[4])
        d = parse_coords(line[2])
        if p2 is not None:
            return line[0], (p2[0] + d[0], p2[1] + d[1])
        if p1 is not None:
            return line[4], (p1[0] - d[0], p1[1] - d[1])

    elif line[2] == "between":
        p1 = locations.get(line[0])
        p2 = locations.get(line[3])
        p3 = locations.get(line[5])
        if p1 is not None and p2 is not None:
            return line[5], (int(2 * p1[0] - p2[0]), int(2 * p1[1] - p2[1]))
        if p1 is not None and p3 is not None:
            return line[3], (int(2 * p1[0] - p3[0]), int(2 * p1[1] - p3[1]))
        if p2 is not None and p3 is not None:
            return line[0], (int((p2[0] + p3[0]) / 2), int((p2[1] + p3[1]) / 2))

    return None


def parse_coords(str):
    coords = str.split(",")
    return int(coords[0]), int(coords[1])


def coords_to_string(x, y):
    result = ""
    if x >= 0:
        result += "+"
    result += str(x) + ","
    if y >= 0:
        result += "+"
    result += str(y)
    return result


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
