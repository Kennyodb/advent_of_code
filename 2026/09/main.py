import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    expected_board = [
        list("F7F-.....7"),
        list("|||F..|L.."),
        list("..||FJL-.."),
        list("...LJF-..J"),
        list("L..7#L..-7"),
        list("F..JF-.F7|"),
        list("|F7#L..|||"),
        list("|||F...JLJ"),
        list("||||..---7"),
        list("LJLJL----J")
        ]

    board = []
    for line in input:
        board.append(list(line))

    while True:
        new_board = copy.deepcopy(board)
        for y in range(len(board)):
            for x in range(len(board[y])):
                if board[y][x] != '.':
                    continue
                top = y > 0 and (board[y-1][x] == '|' or board[y-1][x] == '7' or board[y-1][x] == 'F')
                left = x > 0 and (board[y][x-1] == '-' or board[y][x-1] == 'F' or board[y][x-1] == 'L')
                bot = y < len(board)-1 and (board[y+1][x] == '|' or board[y+1][x] == 'J' or board[y+1][x] == 'L')
                right = x < len(board[0])-1 and (board[y][x+1] == '-' or board[y][x+1] == '7' or board[y][x+1] == 'J')
                could_top = top or y > 0 and board[y-1][x] == '.'
                could_left = left or x > 0 and board[y][x-1] == '.'
                could_bot = bot or y < len(board)-1 and board[y+1][x] == '.'
                could_right = right or x < len(board[0])-1 and board[y][x+1] == '.'
                if top and left:
                    new_board[y][x] = 'J'
                elif top and right:
                    new_board[y][x] = 'L'
                elif bot and left:
                    new_board[y][x] = '7'
                elif bot and right:
                    new_board[y][x] = 'F'
                elif top and bot:
                    new_board[y][x] = '|'
                elif left and right:
                    new_board[y][x] = '-'
                elif could_top and could_left and not (could_bot or could_right):
                    new_board[y][x] = 'J'
                elif could_top and could_right and not (could_bot or could_left):
                    new_board[y][x] = 'L'
                elif could_bot and could_left and not (could_top or could_right):
                    new_board[y][x] = '7'
                elif could_bot and could_right and not (could_top or could_left):
                    new_board[y][x] = 'F'
                elif could_top and could_bot and not (could_left or could_right):
                    new_board[y][x] = '|'
                elif could_left and could_right and not (could_top or could_bot):
                    new_board[y][x] = '-'
        if new_board == board:
            break
        board = new_board

    for row in board:
        print(''.join(row))

    print(calculate_cost(board))

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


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
