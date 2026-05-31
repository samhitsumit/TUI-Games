import curses
import random
import time
level = None
while True:
    try:
        level = float(input("Choose your level (1-100) (decimals included):")) * 70
        break
    except Exception:
        pass
    
def main(stdscr):
    shieldTime = -10
    shieldStatus = False
    timeoutTime = 100

    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(timeoutTime)

    orbit_blue = [
        (10, 28), (9, 27), (8, 26), (7, 24), (6, 22),
        (6, 20), (6, 18), (7, 16), (8, 14), (9, 13),
        (10, 12), (11, 13), (12, 14), (13, 16), (14, 18),
        (14, 20), (14, 22), (13, 24), (12, 26), (11, 27),
    ]
    orbit_red = [
        (10, 48), (9, 47), (8, 46), (7, 44), (6, 42),
        (6, 40), (6, 38), (7, 36), (8, 34), (9, 33),
        (10, 32), (11, 33), (12, 34), (13, 36), (14, 38),
        (14, 40), (14, 42), (13, 44), (12, 46), (11, 47),
    ]
    orbit_green = [
        (20, 28), (19, 27), (18, 26), (17, 24), (16, 22),
        (16, 20), (16, 18), (17, 16), (18, 14), (19, 13),
        (20, 12), (21, 13), (22, 14), (23, 16), (24, 18),
        (24, 20), (24, 22), (23, 24), (22, 26), (21, 27),
    ]
    orbit_purple = [
        (20, 48), (19, 47), (18, 46), (17, 44), (16, 42),
        (16, 40), (16, 38), (17, 36), (18, 34), (19, 33),
        (20, 32), (21, 33), (22, 34), (23, 36), (24, 38),
        (24, 40), (24, 42), (23, 44), (22, 46), (21, 47),
    ]

    blue_right   = [17, 18, 19, 0, 1, 2, 3]
    blue_down    = [12, 13, 14, 15, 16, 17, 18]
    red_left     = [7, 8, 9, 10, 11, 12, 13]
    red_down     = [12, 13, 14, 15, 16, 17, 18]
    green_up     = [1, 2, 3, 4, 5, 6, 7]
    green_right  = [17, 18, 19, 0, 1, 2, 3]
    purple_up    = [1, 2, 3, 4, 5, 6, 7]
    purple_left  = [7, 8, 9, 10, 11, 12, 13]

    shieldPosition = random.choice([orbit_blue, orbit_green, orbit_purple, orbit_red])[random.randint(0, 19)]
    currentPlanet = "blue"
    i = 0
    meteorites = []

    def spawn_meteorite():
        side = random.choice(["top", "left"])
        if side == "top":
            return {"pos": [0, random.choice([12, 28, 40, 48])], "dir": "down"}
        else:
            return {"pos": [random.choice([13, 18, 22]), 0], "dir": "right"}

    meteorites.append(spawn_meteorite())
    start = time.time()

    while True:
        stdscr.clear()

        if random.randint(1, 100) < 1 and shieldPosition[0] is None:
            shieldPosition = random.choice([orbit_blue, orbit_green, orbit_purple, orbit_red])[random.randint(0, 19)]            

        stdscr.addstr(0, 0, f"Score: {round((time.time() - start) * 10)}")

        stdscr.addstr(10, 20, "🔵")
        stdscr.addstr(10, 40, "🔴")
        stdscr.addstr(20, 20, "🟢")
        stdscr.addstr(20, 40, "🟣")

        new_meteorites = []
        for m in meteorites:
            my, mx = m["pos"]
            for dy in range(5):
                for dx in range(5):
                    y = my + dy
                    x = mx + dx
                    if 0 <= y < curses.LINES and 0 <= x < curses.COLS:
                        stdscr.addstr(y, x, "⬛")

            if m["dir"] == "down":
                m["pos"][0] += 1
            elif m["dir"] == "right":
                m["pos"][1] += 1

            if m["pos"][0] < curses.LINES and m["pos"][1] < curses.COLS:
                new_meteorites.append(m)
        meteorites = new_meteorites

        if random.randint(1, 10000) < level:
            meteorites.append(spawn_meteorite())

        if currentPlanet == "blue":
            y, x = orbit_blue[i]
        elif currentPlanet == "red":
            y, x = orbit_red[i]
        elif currentPlanet == "green":
            y, x = orbit_green[i]
        elif currentPlanet == "purple":
            y, x = orbit_purple[i]

        stdscr.addstr(y, x, "✨" if shieldStatus else "*")

        key = stdscr.getch()
        if key == ord('q'):
            break

        if currentPlanet == "blue":
            if key == curses.KEY_RIGHT and i in blue_right:
                currentPlanet = "red"
                i = i % len(orbit_red)
            elif key == curses.KEY_DOWN and i in blue_down:
                currentPlanet = "green"
                i = i % len(orbit_green)
        elif currentPlanet == "red":
            if key == curses.KEY_LEFT and i in red_left:
                currentPlanet = "blue"
                i = i % len(orbit_blue)
            elif key == curses.KEY_DOWN and i in red_down:
                currentPlanet = "purple"
                i = i % len(orbit_purple)
        elif currentPlanet == "green":
            if key == curses.KEY_UP and i in green_up:
                currentPlanet = "blue"
                i = i % len(orbit_blue)
            elif key == curses.KEY_RIGHT and i in green_right:
                currentPlanet = "purple"
                i = i % len(orbit_purple)
        elif currentPlanet == "purple":
            if key == curses.KEY_UP and i in purple_up:
                currentPlanet = "red"
                i = i % len(orbit_red)
            elif key == curses.KEY_LEFT and i in purple_left:
                currentPlanet = "green"
                i = i % len(orbit_green)

        if currentPlanet == "blue":
            i = (i + 1) % len(orbit_blue)
        elif currentPlanet == "red":
            i = (i + 1) % len(orbit_red)
        elif currentPlanet == "green":
            i = (i + 1) % len(orbit_green)
        elif currentPlanet == "purple":
            i = (i + 1) % len(orbit_purple)

        # ✅ Clean collision check (fixed bug)
        for m in meteorites:
            my, mx = m["pos"]
            if my <= y < my + 5 and mx <= x < mx + 5:
                if not shieldStatus:
                    exit(f"💥 You got hit by an asteroid!\nYou scored: {round((time.time() - start) * 10)}")

        # ✅ Speed up every 17 seconds
        if int(time.time() - start) % 17 < 0.1:
            timeoutTime = max(20, timeoutTime - 1)
            stdscr.timeout(timeoutTime)

        # ✅ Shield pickup
        if y == shieldPosition[0] and x == shieldPosition[1]:
            shieldStatus = True
            shieldTime = time.time()
            shieldPosition = [None, None]  


        # ✅ Shield timeout
        if (time.time() - shieldTime) > 5:
            shieldStatus = False

        stdscr.refresh()

if __name__ == "__main__":
    curses.wrapper(main)
