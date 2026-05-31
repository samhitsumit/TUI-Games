import curses
import time
import threading
import random

levels = {"1" : 1.7, "2" : 1.34, "3" : 0.75}

while True:
    try:
        level = input("Select the level (1, 2, or 3):")
        virusSpeed = levels[level]
        break

    except KeyError:
        print("Invalid input")
        

# 🔥 Firewall states
fireActive = [False, False, False]

# Overdrive lanes
overDrive = [False, False, False]  # Track overdrive state for each lane
overDriveUse = [True, True, True]

# 🧼 Antivirus cooldowns
antivirusInUse = [False, False, False]

# Whirlpool use
whirlpoolUse = True

# 🦠 Virus positions for each lane
virus_positions = [
    [20, 27, 31, 44],  # Lane 1 (row 0)
    [24, 29, 35, 42],  # Lane 2 (row 2)
    [25, 30, 36, 43],  # Lane 3 (row 4)
]

# Thread synchronization lock
lock = threading.Lock()

# 🧨 Overdrive function: Make lane invincible for 6.5s
def overdrive(lane):
    with lock:  # Ensure thread safety
        if not overDrive[lane] and overDriveUse[lane] == True:  # Only activate if not already active
            overDrive[lane] = True
            overDriveUse[lane] = False
            print(f"Overdrive activated for lane {lane + 1}")  # Debug output
            time.sleep(6.5)  # Lane is invincible for 6.5 seconds
            print(f"Overdrive completed for lane {lane + 1}")  # Debug output
            overDrive[lane] = False
            time.sleep(20)  # Cooldown for 15 seconds before it can be used again
            overDriveUse[lane] = True
        else:
            print(f"Overdrive for lane {lane + 1} is already active!")  # Debug message when Overdrive is already active

# 🛡 Firewalls
def firewall(lane):
    fireActive[lane] = True
    time.sleep(4)
    fireActive[lane] = False

# 🧹 Antiviruses
def antivirus(lane):
    if not antivirusInUse[lane]:
        antivirusInUse[lane] = True
        virus_positions[lane][:] = []
        time.sleep(4)
        virus_positions[lane][:] = [20, 27, 31, 44] if lane == 0 else \
                                   [24, 29, 35, 42] if lane == 1 else \
                                   [25, 30, 36, 43]
        time.sleep(32)
        antivirusInUse[lane] = False


def whirlpool():
    global whirlpoolUse
    if whirlpoolUse == True:
        whirlpoolUse = False
        for lane in range(3):
            for virus in range(len(virus_positions[1])):
                virus_positions[lane][virus] = random.randint(0, 44)
        time.sleep(25)
        whirlpoolUse = True        

# 🔠 Command maps
commands = {
    "f1": lambda: firewall(0),
    "f2": lambda: firewall(1),
    "f3": lambda: firewall(2),
    "a1": lambda: antivirus(0),
    "a2": lambda: antivirus(1),
    "a3": lambda: antivirus(2),
    "o1": lambda: overdrive(0),
    "o2": lambda: overdrive(1),
    "o3": lambda: overdrive(2),
    "wh": whirlpool
}

def main(stdscr):
    core_healths = [5, 5, 5]
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    command = ""
    last_move_time = time.time()

    stdscr.addstr("""
      
      🛡️ How to Play — Terminal Virus Defense
            You’re defending 3 server cores from waves of viruses 🦠 coming down 3 lanes.
            Type commands to activate defenses:
                f1, f2, f3 — 🔥 Firewall: Halts viruses in a lane for 4 seconds
                a1, a2, a3 — 🧼 Antivirus: Destroys all viruses in a lane (30s cooldown)
                o1, o2, o3 — ⚡ Overdrive: Makes a lane invincible for 6.5s (20s cooldown)
                wh — 🌪️ Whirlpool: Randomizes all virus positions (25s cooldown)
            Use backspace to edit and Enter to run a command.
            You lose if a core takes 5 hits and becomes [CORRUPTED].
            Try to survive as long as possible! 🧠⌨️
      
      """)
    stdscr.refresh()
    time.sleep(10)

    start = time.time()
    while True:
        stdscr.clear()

        # Print command info
        stdscr.addstr(10, 65, "'f[1-3]'  Holds viruses back for 4s")
        for i in range(3):
            if not antivirusInUse[i]:
                stdscr.addstr(12 + i, 65, f"'a{i+1}'  Kill all viruses (30s cooldown)")

        for i in range(3):
            if overDriveUse[i] == True:
                stdscr.addstr(20 + i, 65, f"'o{i+1}'  Make all selected lane's core invincible for 6.5s (20s cooldown)")

        stdscr.addstr(30, 65, "CRAZY BUISNESS")
        if whirlpoolUse == True:
            stdscr.addstr(32, 65, "wh randomises all virus positions (cooldown 25s)")

        # Draw cores
        for i in range(0, 6, 2):  # row 0, 2, 4
            core = core_healths[i // 2]
            if core > 0:
                label = "[CORE]"
            elif core <= 0:
                label = "[CORRUPTED]"     
            if overDrive[i // 2] == True:  # Check if overdrive is active
                label = "[ODRV]"

            stdscr.addstr(i, 0, label)
            stdscr.addstr(i, 70, "💙|" * core)
            stdscr.addstr(i + 1, 6, "‾" * 40)

        # Draw firewalls
        for lane in range(3):
            if fireActive[lane]:
                stdscr.addstr(lane * 2, 7, "⌇" * 25)

        # Draw viruses
        for lane in range(3):
            for x in virus_positions[lane]:
                if x > 0:
                    stdscr.addstr(lane * 2, x + 5, "🦠")

        # Draw time survived
        stdscr.addstr(8, 7, f"{time.time() - start}s")            

        # Draw input
        stdscr.addstr(11, 7, ">")
        stdscr.addstr(11, 9, command)
        stdscr.refresh()

        # Move viruses every 1s
        if time.time() - last_move_time >= virusSpeed:
            for lane in range(3):
                if not fireActive[lane]:
                    for i in range(len(virus_positions[lane])):
                        virus_positions[lane][i] -= 1
            last_move_time = time.time()

        # Handle input
        key = stdscr.getch()
        if key in (curses.KEY_BACKSPACE, 127, 8):
            command = command[:-1]
        elif key in (curses.KEY_ENTER, 10, 13):
            func = commands.get(command.strip())
            if func:
                threading.Thread(target=func).start()  # Running function in a new thread
            command = ""
        elif key != -1 and 32 <= key <= 126:
            command += chr(key)

        # Collision detection
        for lane in range(3):
            for i in range(len(virus_positions[lane])):
                # Only damage if Overdrive isn't active
                if virus_positions[lane][i] <= 0: 
                    if overDrive[lane] == False:
                        core_healths[lane] -= 1
                    virus_positions[lane][i] = 44

        # Quit key
        if key == ord("q"):
            exit()

# Run the game
curses.wrapper(main)
