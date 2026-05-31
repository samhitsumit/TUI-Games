#!/usr/bin/env python3
import curses
import time
from random import randint
import math


userSpeed = int(input("Set your travel speed. Higher means faster but you will miss more locations (recommended to use 2-3)(you might not be able to get to the exit, you will get the rules after this):"))
def main(stdscr):
    patrollerIndex = 0
    trackingRounds = 0
    spaceBarClickedState = "np"
    travelSpeed = userSpeed
    health = 3
    # Clear screen and configure
    curses.curs_set(0)          # Hide the cursor
    stdscr.nodelay(True)        # Non-blocking input
    stdscr.timeout(100)         # Refresh every 100 ms

    # Initial warp positions
    warps = [{"Y": randint(0, 40), "X": randint(0, 90)} for _ in range(30)]
    powerY, powerX = None, None
    lifeY, lifeX = None, None


    playerY, playerX = 0, 90
    enemyY, enemyX = 0, 0

    stdscr.addstr(0, 0, """

    How to Play — run and live
        You are 😀, trying to survive in a large arena.
        An enemy (E) chases you. If it catches you three times, you lose.
        Use arrow keys (↑ ↓ ← →) to move around.
        Collect:
            ❤️ hearts to restore health.
            * stars to get a speed boost (short dash).
        Watch for warps (invisible spots) — they randomly teleport you.
        Choose a travel speed at the start:
            Higher = faster, but harder to control and may skip over things.
        Survive as long as you can. Time is shown on the right.
        Please full screen
    """)
    stdscr.refresh()
    time.sleep(10)

    start = time.time()

    while True:
        key3 = stdscr.getch()
        if key3 == ord(" ") and spaceBarClickedState == "np":
            spaceBarClickedState = "p"
        elif key3 == ord(" ") and spaceBarClickedState == "p":
            spaceBarClickedState = "np"

        while spaceBarClickedState == "np":

            spaceBarClickedState = "np"    
            stdscr.clear()
            stdscr.addstr(0, 95, "|" + ("█̲̅|" * health) + "\n")
            stdscr.addstr(5, 95, str(time.time() - start))

            if patrollerIndex == 827:
                patrollerIndex = 0

            patrollerIndex += 1

            # Draw top and bottom borders
            for x in range(0, 91):
                stdscr.addstr(0, x, "-")      # Top
                stdscr.addstr(41, x, "-")     # Bottom

            # Draw left and right borders
            for y in range(0, 42):  # 0 through 41 (to include bottom border)
                stdscr.addstr(y, 0, "|")      # Left
                stdscr.addstr(y, 90, "|")     # Right

            # Draw corners
            stdscr.addstr(0, 0, "+")          # Top-left
            stdscr.addstr(0, 90, "+")         # Top-right
            stdscr.addstr(41, 0, "+")         # Bottom-left
            stdscr.addstr(41, 90, "+")        # Bottom-right

            # Draw the character and enemy
            stdscr.addstr(playerY, playerX, "😀")
            stdscr.addstr(enemyY, enemyX, "E")


            # Random power-up generation
            if randint(0, 100) < 30 and powerX is None:
                powerY, powerX = randint(0, 40), randint(0, 82)
                lifeY, lifeX = randint(0, 40), randint(0, 82)

            if powerY:
                stdscr.addstr(powerY, powerX, "*")

            if lifeY:
                stdscr.addstr(lifeY, lifeX, "❤️")

            # Get user input
            key = stdscr.getch()

            # Player movement
            if key == curses.KEY_UP:
                playerY = max(0, playerY - travelSpeed)

            elif key == curses.KEY_LEFT:
                playerX = max(0, playerX - travelSpeed)

            elif key == curses.KEY_RIGHT:
                playerX = min(90, playerX + travelSpeed)

            elif key == curses.KEY_DOWN:
                playerY = min(40, playerY + travelSpeed)


            if ((playerX == enemyX) and (playerY == enemyY) and health == 0):                
                timeSurvied = f"{int((time.time() - start) // 60)} mins {(time.time() - start) % 60}s"
                exit(f"The enemy 💀ed you\nYou survived for {timeSurvied}")

            elif health > 0 and (playerX == enemyX) and (playerY == enemyY):
                health = health - 1    
                playerX = 0
                playerY = 0

            # Enemy tracking logic
            dy = playerY - enemyY
            dx = playerX - enemyX

            if abs(dy) > abs(dx):
                enemyY += 1 if dy > 0 else -1
            else:
                enemyX += 1 if dx > 0 else -1

            # Ensure within bounds
            enemyY = max(0, min(enemyY, 40))
            enemyX = max(0, min(enemyX, 90))


            stdscr.refresh()

            # Power-up touch logic
            if playerY == powerY and playerX == powerX:
                playerX = min(90, playerX + 6)
                powerY, powerX = None, None

            if playerY == lifeY and playerX == lifeX:
                health = health + 1
                lifeY, lifeX = None, None    

            # Warp logic
            for warp in warps:
                if playerY == warp["Y"] and playerX == warp["X"]:
                    playerY, playerX = randint(0, 40), randint(0, 90)
                    warps[randint(0, 29)]["Y"] = randint(0, 40)
                    warps[randint(0, 9)]["X"] = randint(0, 90)

            # Powers slow dowm
            if lifeX and (abs(playerX - lifeX)) < 4 and (abs(playerY - lifeY)) < 4:
                travelSpeed = userSpeed - 1

            elif powerX and (abs(playerX - powerX)) < 4 and (abs(playerY - powerY)) < 4:
                travelSpeed = userSpeed - 1

            else:
                travelSpeed = userSpeed        

            
# Start the game
curses.wrapper(main)
