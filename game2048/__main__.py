import sys

from game2048 import env

try:
    # human, random
    env.main(sys.argv[1])
except IndexError:
    env.main("human")
