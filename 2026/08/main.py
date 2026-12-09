import re, sys, os, copy, dataclasses, time, math, itertools


TEST = False
def main():
    start_time = time.perf_counter()
    with open('../test_input' if TEST else '../input', 'r') as f:
        input = f.read().splitlines()
    print('input:')
    print(input)

    pwd = input[0].split(" ")[1]
    pwd_start = int(input[1].split(" ")[2])
    pwd_length = int(input[2].split(" ")[2])

    pwd_start += 100000000000000

    n = 1
    size = len(pwd)
    while size  < pwd_start + pwd_length:
        size += n
        n+=1
    min_input_size = n+n
    print(str(size) + " - requires input size: " +  str(min_input_size))

    n = 1
    while len(pwd) < min_input_size:
        s = pwd[n-1:n+n-1]
        pwd += s[::-1]
        n += 1

    pos = len(pwd)
    while pos + n < pwd_start:
        pos += n
        n += 1

    s = pwd[n-1:n+n-1][::-1]
    result = s[pwd_start-pos-1:pwd_start-pos-1+pwd_length]
    print(result)

    print("Took " + str(time.perf_counter() - start_time) + " seconds")


def pt1(pwd, pwd_start, pwd_length):
    n = 1
    while len(pwd) < pwd_start + pwd_length:
        s = pwd[n-1:n+n-1]
        pwd += s[::-1]
        n += 1
    print(pwd[pwd_start-1:pwd_start+pwd_length-1])


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    main()
