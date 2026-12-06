import re, sys, os, copy, dataclasses, time, math, itertools
from collections import deque

TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    ids = {}
    for line in input:
        dash = line.index('-')
        n1 = int(line[:dash])
        for n2 in [int(s) for s in line[dash+1:].split(',')]:
            ids.setdefault(n1, set()).add(n2)
            ids.setdefault(n2, set()).add(n1)

    pt1(ids)

    # distance to edge:
    # 2026: 10
    # 1: 4 (36)
    # 2: 7 (33)
    # 3: 4 (36)

    d1 = shortest_path(2026, 1, ids)
    d2 = shortest_path(2026, 2, ids)
    d3 = shortest_path(2026, 3, ids)

    print('d1: ' + str(d1)) # 39
    print('d2: ' + str(d2)) # 8
    print('d3: ' + str(d3)) # 43

    # total width and height: 41
    # all x are in [20,62]
    # all y are in [26,66]

    # 2026 is 10 from edge, so
    # x in [30,52]
    # y in [36,56]

    # abs(x - 47) + abs(y - 30) = 39
    # abs(x - 29) + abs(y - 59) = 8
    # abs(x - 56) + abs(y - 35) = 43

    for x in range(30, 52 + 1):
        for y in range(36, 56 + 1):
            if abs(x - 47) + abs(y - 30) == d1 and \
                abs(x - 29) + abs(y - 59) == d2 and \
                abs(x - 56) + abs(y - 35) == d3:
                print('x: ' + str(x) + ' y: ' + str(y))


    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def shortest_path(start, end, ids):
    distance = 0
    points = [start]
    visited = set()
    visited.add(start)
    while True:
        distance += 1
        next_points = []
        for point in points:
            for neighbour in ids.get(point):
                if neighbour == end:
                    return distance
                if neighbour not in visited:
                    next_points.append(neighbour)
                    visited.add(neighbour)
        points = next_points


def pt1(ids):
    distance_to_edge = {}
    queue = deque()
    for (id, neighbours) in ids.items():
        if len(neighbours) < 4:
            distance_to_edge[id] = 0
            queue.append(id)

    while len(queue) > 0:
        id = queue.popleft()
        distance = distance_to_edge[id]
        for neighbour in ids.get(id):
            if neighbour not in distance_to_edge or distance_to_edge.get(neighbour) > distance:
                distance_to_edge[neighbour] = distance + 1
                queue.append(neighbour)

    print('distance_to_edge: ' + str(distance_to_edge))


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
