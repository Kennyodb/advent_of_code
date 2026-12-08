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
        next_todo = []
        for line in todo:
            solution = try_solve(line, locations)
            if solution is not None:
                locations[solution[0]] = solution[1]
                print("solved: " + solution[0] + " = " + str(solution[1]))
            else:
                next_todo.append(line)
        if len(next_todo) == len(todo):
            print("!!! DEAD END !!!")
            print()
            break
        todo = next_todo


    while True:
        new_todo = reduce_duplicates(todo)
        # new_todo = prune_dead_ends(new_todo, locations)
        if len(new_todo) == len(todo):
            break
        todo = new_todo
    print()

    print(str(len(todo)) + " unsolved:")
    # for line in todo:
    #     print(line)


    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def prune_dead_ends(lines, solved_ids):
    counts = {}
    for line in lines:
        for id in get_ids(line):
            counts.setdefault(id, []).append(line)

    lines = copy.deepcopy(lines)
    for id, id_lines in counts.items():
        if len(id_lines) == 1 and not id in solved_ids:
            print("Pruning line: " + str(id_lines[0]))
            if id_lines[0] in lines:
                lines.remove(id_lines[0])
    return lines



def collapse_equal_ids(lines):
    x, lines = extract("X", lines)
    id1 = x[0]
    id2 = x[3]
    id3 = x[5]
    for line in lines:
        if line[2] == "between":
            other_ids = get_ids(line)
            if other_ids[1] == id2 and other_ids[2] == id3 \
                    or other_ids[1] == id3 and other_ids[2] == id2:
                print("Replacing all " + other_ids[0] + " with " + id1)
                lines = replace_all(other_ids[0], id1, lines)
    add_if_not_duplicate(x, lines)


def reduce_duplicates(lines):
    for i in range(len(lines)):
        for j in range(i+1, len(lines)):
            to_replace = reduce(lines[i], lines[j])
            if to_replace is not None:
                return replace_all(to_replace[0], to_replace[1], lines)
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

    if result is not None and result[0] == "X":
        return result[1], result[0]
    return result


def extract(id, lines):
    x = None
    new_lines = []
    for line in lines:
        if line[0] == id:
            x = line
        else:
            new_lines.append(line)
    return x, new_lines


def replace_all(id_from, id_to, lines):
    new_lines = []
    altered_lines = []
    for line in lines:
        changed = False
        for i in range(len(line)):
            if line[i] == id_from:
                line[i] = id_to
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

def try_solve(line, locations):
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



# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
