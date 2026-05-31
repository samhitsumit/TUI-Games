import curses
import _curses
import random
import time

MAX_Y = 50
MAX_X = 50
MIN_Y = 30
MIN_X = 70


def draw_border(stdscr):
    for x in range(MAX_X):
        stdscr.addch(0, x, '-')
        stdscr.addch(MAX_Y - 1, x, '-')
    for y in range(MAX_Y):
        stdscr.addch(y, 0, '|')
        stdscr.addch(y, MAX_X - 1, '|')

def give_me_the_money(stdscr, moneyLocations):
    for i in moneyLocations:
        stdscr.addstr(i["Y"], i["X"], "💵")

def check_terminal_size(stdscr):
    height, width = stdscr.getmaxyx()
    
    while height < MAX_Y or width < MAX_X:
        stdscr.clear()
        stdscr.addstr(0, 0, f"Error: Terminal size too small! ({height}x{width})")
        stdscr.addstr(1, 0, f"Minimum required size is {MIN_Y}x{MIN_X}.")
        stdscr.addstr(2, 0, "Please resize your terminal and press any key to continue.")
        stdscr.refresh()
        stdscr.getch()
        height, width = stdscr.getmaxyx()  # Recheck terminal size after user presses a key

def main(stdscr):
    powerTime = 0
    moneyCount = 0
    cameraTypes = {
        "UP":
        """
    ^^^^^^^^^^^
     ^^^^^^^^^
      ^^^^^^^
       ^^^^^        
        ^^^
         c
        """,
        "RIGHT":
        """
             >
            >>
           >>>
          >>>>
         >>>>>       
        c>>>>>
         >>>>>
          >>>>
           >>>
            >>
             >
        """,
        "DOWN":
        """
         c
        ⌄⌄⌄
       ⌄⌄⌄⌄⌄
      ⌄⌄⌄⌄⌄⌄⌄
     ⌄⌄⌄⌄⌄⌄⌄⌄⌄
    ⌄⌄⌄⌄⌄⌄⌄⌄⌄⌄⌄
   ⌄⌄⌄⌄⌄⌄⌄⌄⌄⌄⌄⌄⌄
        """, 
        "LEFT":
        """
   <     
   <<    
   <<<   
   <<<<  
   <<<<<
   <<<<<c
   <<<<<  
   <<<<
   <<<
   <<
   <  
      """
    }

    directions = ["UP", "DOWN", "LEFT", "RIGHT"]

    moneyPlaces = [{"Y" : random.randint(2, 48), "X" : random.randint(2, 48)} for _ in range(10)]

    curses.curs_set(0)
    stdscr.nodelay(False)
    stdscr.keypad(True)

    playerY, playerX = 0, 0  # Start inside the border
    magnetTime = 0

    # Camera placement with overlap check
# Camera placement with shape safety
    cameraPositions = []
    cameraOrientations = []

    # Display the "how to play"

    stdscr.addstr(0, 0, """

🕵️‍♂️How to Play — Robbery
    You are @ — the thief.
    Use arrow keys (↑ ↓ ← →) to move.
    Collect 💵 money piles spread around the map.
    Avoid getting caught by rotating security cameras — if they spot you, it’s game over!
    Pick up:
        👻 (Invisibility power-up) to become undetectable for a few seconds.
        🧲 (Magnet power-up) to auto-collect nearby money.
    Exit through the 🚪 door at (48, 48) once you’ve collected enough money — or just want to escape.
    Press q to quit anytime.

    """)
    stdscr.refresh()

    time.sleep(10)

    while len(cameraPositions) < 6:
        orientation = random.choice(directions)
        shape_lines = cameraTypes[orientation].strip("\n").split("\n")

        # Find 'c' position in the shape
        c_row = c_col = None
        for row_index, line in enumerate(shape_lines):
            if 'c' in line:
                c_row = row_index
                c_col = line.index('c')
                break

        if c_row is None or c_col is None:
            continue  # Malformed shape, skip

        shape_height = len(shape_lines)
        shape_width = max(len(line) for line in shape_lines)

        # Compute top-left offset from the 'c' position
        top_offset = c_row
        left_offset = c_col
        bottom_offset = shape_height - c_row - 1
        right_offset = shape_width - c_col - 1

        # Ensure full shape stays within the bounds
        y = random.randint(top_offset + 1, MAX_Y - bottom_offset - 2)
        x = random.randint(left_offset + 1, MAX_X - right_offset - 2)

        # Check for overlap
        overlap = False
        for cam in cameraPositions:
            if abs(cam["Y"] - y) < shape_height and abs(cam["X"] - x) < shape_width:
                overlap = True
                break

        if not overlap:
            cameraPositions.append({"Y": y, "X": x})
            cameraOrientations.append(orientation)


    powerY, powerX, magnetY, magnetX = random.randint(2, 48), random.randint(2, 48), random.randint(2, 48), random.randint(2, 48)

    powerStatus = None
    magnetStatus = None
    start = time.time()

    # Check if the terminal is large enough before starting
    check_terminal_size(stdscr)

    while True:
        stdscr.clear()
        stdscr.addstr(10, 60, str(moneyCount))

        if powerStatus:
            stdscr.addstr(20, 60, f"Invisible")

        if magnetStatus:
            stdscr.addstr(25, 60, f"Magnetic")    

        stdscr.addstr(powerY, powerX, "👻")
        stdscr.addstr(magnetY, magnetX, "🧲")

        draw_border(stdscr)  # ✅ Re-draw border each frame
        give_me_the_money(stdscr, moneyPlaces)

        if (time.time() - start) % 3 < 0.1:
            cameraOrientations = [random.choice(directions) for _ in range(6)]

        stdscr.addstr(48, 48, "🚪")

        # Draw cameras
        # Draw cameras
        iters = 0
        for i in range(6):
            orientation = cameraOrientations[i]
            shape_lines = cameraTypes[orientation].strip("\n").split("\n")
            y = cameraPositions[i]["Y"]
            x = cameraPositions[i]["X"]

            # Find the position of 'c' in the shape and calculate the drawing position
            c_row = c_col = None
            for row_index, line in enumerate(shape_lines):
                if 'c' in line:
                    c_row = row_index
                    c_col = line.index('c')
                    break  # Assume only one 'c' per shape

            if c_row is None or c_col is None:
                continue  # Skip drawing if 'c' not found in shape

            for j, line in enumerate(shape_lines):
                draw_y = y - c_row + j
                draw_x = x - c_col

                if 0 <= draw_y < MAX_Y and draw_x < MAX_X:
                    try:
                        line_to_draw = line[:max(0, MAX_X - draw_x)]  # Limit line length
                        stdscr.addstr(draw_y, draw_x, line_to_draw)
                    except _curses.error:
                        pass



                # Skip drawing if the camera is out of bounds vertically or horizontally
                # if draw_y >= MAX_Y or draw_x >= MAX_X:
                #     continue


        # Check for camera touching
        if not powerStatus:
            for i in range(6):  # Check all 6 cameras
                orientation = cameraOrientations[i]
                camY = cameraPositions[i]["Y"]
                camX = cameraPositions[i]["X"]

                if orientation == "UP":
                    if abs(playerX - camX) <= abs(camY - playerY) and 0 < (camY - playerY) <= 5:
                        print("You got caught ☹️")
                        time.sleep(1)
                        exit()

                elif orientation == "DOWN":
                    if abs(playerX - camX) <= abs(camY - playerY) and -5 <= (camY - playerY) < 0:
                        print("You got caught ☹️")
                        time.sleep(1)
                        exit()

                elif orientation == "LEFT":
                    if abs(playerY - camY) <= abs(playerX - camX) and 5 >= (camX - playerX) > 0:
                        print("You got caught ☹️")
                        time.sleep(1)
                        exit()

                elif orientation == "RIGHT":
                    if abs(playerY - camY) <= abs(playerX - camX) and 0 < (playerX - camX) <= 5:
                        print("You got caught ☹️")
                        time.sleep(1)
                        exit()


        # Draw player
        if 0 <= playerY < MAX_Y and 0 <= playerX < MAX_X:
            stdscr.addstr(playerY, playerX, "@")

        stdscr.refresh()

        key = stdscr.getch()

        # Check for money collection
        if magnetStatus:
            for i in moneyPlaces:
                if abs(playerY - i["Y"]) < 4 and abs(playerX - i["X"]) < 4:
                    moneyPlaces.remove(i)
                    moneyCount += 1

        else:
            for i in moneyPlaces:
                if playerY == i["Y"] and playerX == i["X"]:
                    moneyPlaces.remove(i)
                    moneyCount += 1

        #  Move player        
        if key == curses.KEY_UP:
            if playerY > 1:
                playerY -= 1
        elif key == curses.KEY_DOWN:
            if playerY < MAX_Y - 2:
                playerY += 1
        elif key == curses.KEY_LEFT:
            if playerX > 1:
                playerX -= 1
        elif key == curses.KEY_RIGHT:
            if playerX < MAX_X - 2:
                playerX += 1
        elif key == ord('q'):
            break

        # Check for exit
        if playerX == 48 and playerY == 48:
            break

        # Check for power up
        if playerY == powerY and playerX == powerX:
            powerStatus = True
            powerTime = time.time()
            powerY, powerX = random.randint(2, 48), random.randint(2, 48)

        if time.time() - powerTime > 5:
            powerStatus = None
        
        # Check magnet
        if playerY == magnetY and playerX == magnetX:
            magnetY, magnetX = random.randint(2, 48), random.randint(2, 48)
            magnetStatus = True
            magnetTime = time.time()

        if time.time() - magnetTime > 9:
            magnetStatus = None    


    stdscr.addstr(0, 0, f"You won! You stole ${moneyCount}M.")
    time.sleep(1)

curses.wrapper(main)


