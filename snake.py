import curses
import time
import random


def check_terminal_size(stdscr):
    height, width = stdscr.getmaxyx()
    
    while height < 40 or width < 80:
        stdscr.clear()
        stdscr.addstr(0, 0, f"Error: Terminal size too small! ({height}x{width})")
        stdscr.addstr(1, 0, f"Minimum required size is {45}x{90}.")
        stdscr.addstr(2, 0, "Please resize your terminal and press any key to continue.")
        stdscr.refresh()
        stdscr.getch()
        height, width = stdscr.getmaxyx()  # Recheck terminal size after user presses a key

def displayBoundries(stdscr):
    # Draw vertical walls on columns 0 and 79 for rows 0 to 39
    for y in range(40):
        stdscr.addstr(y, 0, "|")
        stdscr.addstr(y, 79, "|")

    # Draw horizontal walls on rows 0 and 39 for columns 0 to 79
    for x in range(80):
        stdscr.addstr(0, x, "‾")
        stdscr.addstr(39, x, "_")

def main(stdscr):

    invisibleLocation = [random.randint(5, 35), random.randint(5, 75)]
    invisibleStatus = False
    invisileTime = -8

    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    # Start snake roughly in middle inside playable area
    snakePositions = [[20, 40]]  # y=20, x=40
    direction = curses.KEY_LEFT

    start = time.time()
    justGrew = False

    check_terminal_size(stdscr)

    stdscr.addstr(0, 0, """

    🐍 How to Play — Snake
        A remix of the classic nokea snake game
        You control the snake made of ● (or ▴ when invisible).
        Use arrow keys (↑ ↓ ← →) to move inside the box.
        The snake grows over time — avoid hitting:
        The walls (border of the screen)
        Your own body (unless you’re invisible)
        Grab the * power-up to become invisible for 6 seconds.
        While invisible, you won’t die from hitting yourself.
        Survive as long as you can!

    """)
    stdscr.refresh()
    time.sleep(10)

    while True:
        stdscr.clear()
        displayBoundries(stdscr)

        # Draw snake body
        for pos in snakePositions:
            if invisibleStatus:    
                stdscr.addstr(pos[0], pos[1], "▴")

            else:
                stdscr.addstr(pos[0], pos[1], "●")    

        # Print power up
        stdscr.addstr(invisibleLocation[0], invisibleLocation[1], "*")        

        stdscr.refresh()

        key = stdscr.getch()
        if key in (curses.KEY_UP, curses.KEY_RIGHT, curses.KEY_DOWN, curses.KEY_LEFT):
            opposite_directions = {
                curses.KEY_UP: curses.KEY_DOWN,
                curses.KEY_DOWN: curses.KEY_UP,
                curses.KEY_LEFT: curses.KEY_RIGHT,
                curses.KEY_RIGHT: curses.KEY_LEFT
            }
            if key != opposite_directions.get(direction, None):
                direction = key

        head_y, head_x = snakePositions[0]

        # Move snake head with limits (inside walls)
        if direction == curses.KEY_LEFT:
            new_head = [head_y, max(1, head_x - 1)]
        elif direction == curses.KEY_RIGHT:
            new_head = [head_y, min(78, head_x + 1)]
        elif direction == curses.KEY_UP:
            new_head = [max(1, head_y - 1), head_x]
        elif direction == curses.KEY_DOWN:
            new_head = [min(38, head_y + 1), head_x]

        # Grow every 0.5 seconds, else move normally
        if (time.time() - start) % 0.35 < 0.1:
            snakePositions = [new_head] + snakePositions
            justGrew = True
        else:
            snakePositions = [new_head] + snakePositions[:-1]
            justGrew = False

        # Check wall collision (if head hits walls at rows 0 or 39, cols 0 or 79)
        if snakePositions[0][0] in (0, 39) or snakePositions[0][1] in (0, 79):
            exit("You died 😔")

        # Check snake overlap only if not just grew
        if len(snakePositions) > len(set(tuple(pos) for pos in snakePositions)) and not justGrew and not invisibleStatus:
            exit("You died 😔")

        # Check if touching invisibility
        if snakePositions[0] == invisibleLocation:
            invisibleStatus = True
            invisileTime = time.time()
            invisibleLocation = [random.randint(5, 35), random.randint(5, 75)]

        # Check if invisble is done
        if time.time() - invisileTime > 6:
            invisibleStatus = False   


curses.wrapper(main)
