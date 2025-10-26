import curses
import time
import random
import sys
import os

def resource_path(relative_path):
    """Return absolute path to resource, works for dev and PyInstaller exe."""
    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        base_path = os.path.dirname(sys.executable)
    else:
        # Running as normal script
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

if getattr(sys, 'frozen', False):
    app_path = os.path.dirname(sys.executable)
else:
    app_path = os.path.dirname(os.path.abspath(__file__))
os.chdir(app_path)


def typing_test(stdscr, target_text):
    # Initialize colors
    stdscr.clear()
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)  # correct char
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)    # wrong char
    correct_color = curses.color_pair(1)
    wrong_color = curses.color_pair(2)

    curses.curs_set(0)  # Hide cursor while typing
    stdscr.clear()

    # Prepare multi-line text for wrapping
    max_width = curses.COLS - 1
    lines = []
    for i in range(0, len(target_text), max_width):
        lines.append(target_text[i:i+max_width])

    for idx, line in enumerate(lines):
        stdscr.addstr(idx, 0, line)

    input_str = ""
    totalpress=0
    wrongpress=0
    start_time = None

    while True:
        key = stdscr.getch()

        # Start timer on first printable key
        if start_time is None and 32 <= key <= 126:
            start_time = time.time()

        # Finish typing
        if key in [10, 13] or len(input_str) >= len(target_text):
            break

        # Backspace
        elif key in [8, 127]:
            if len(input_str) > 0:
                index = len(input_str) - 1
                input_str = input_str[:-1]
                
                y_pos = index // max_width
                x_pos = index % max_width
                stdscr.addch(y_pos, x_pos, target_text[index])

        # Printable character
        elif 32 <= key <= 126:
            if len(input_str) < len(target_text):
                index = len(input_str)
                char = chr(key)
                is_correct = char == target_text[index]
                totalpress += 1
                if not is_correct:
                    wrongpress += 1
                y_pos = index // max_width
                x_pos = index % max_width
                color = correct_color if is_correct else wrong_color
                stdscr.addch(y_pos, x_pos, char, color)
                input_str += char

        # Real-time WPM
        if start_time:
            elapsed_seconds = max(time.time() - start_time, 1e-5)
            wpm = (len(input_str) / 5) / (elapsed_seconds / 60)
            stdscr.addstr(len(lines)+1, 0, " " * 40)
            stdscr.addstr(len(lines)+1, 0, f"WPM: {wpm:.2f}")

        # Real-time Accuracy
        if len(input_str) > 0:
            acc_percent = ((totalpress - wrongpress) / totalpress) * 100
            stdscr.addstr(len(lines)+2, 0, " " * 40)
            stdscr.addstr(len(lines)+2, 0, f"Accuracy: {acc_percent:.2f}%")
        else:
            stdscr.addstr(len(lines)+2, 0, "Accuracy: 100.00%")

        stdscr.refresh()

    # Show final typed text
    stdscr.addstr(len(lines)+4, 0, f"You typed: {input_str}")
    stdscr.refresh()
    curses.curs_set(1)  # Show cursor
    stdscr.addstr(len(lines)+6, 0, "Press any key to continue...")
    stdscr.getch()
    return wpm, acc_percent

def get_input(stdscr, prompt_string):
    curses.echo()
    stdscr.addstr(0, 0, prompt_string)
    stdscr.refresh()
    stdscr.addstr(1, 0, ">> ")
    user_input = stdscr.getstr(1, len(">>"), 20)
    curses.noecho()
    return user_input.decode('utf-8')

def main(stdscr):
    stdscr.clear()
    stdscr.addstr(0, 0, "Welcome to the Typing Test! Press any key to start...")
    stdscr.refresh()
    stdscr.getch()
    itr=0
    choice = 'y'
    while choice.lower() == 'y':
        
        stdscr.clear()
        stdscr.addstr(0, 0, "Put sample.txt file in the same directory as this program.")
        stdscr.refresh()
        stdscr.addstr(1, 0, "Press any key to continue...")
        stdscr.getch()
        stdscr.clear()
        stdscr.refresh()
        choice = get_input(stdscr, "Do you want to start typing? (y/n): ")
        if choice.lower() != 'y':
            break
        p=""
       
        try:
            with open(resource_path("sample.txt"), "r") as file:
                p = file.read()
                
        except FileNotFoundError:
            stdscr.clear()
            stdscr.addstr(0, 0, "sample.txt file not found in the directory.Press any key to continue...")
            stdscr.refresh()
            stdscr.getch()
            continue
        

        if '\n' in p:
         paras = list(p.split('\n'))
        else:
         paras = [p]

        
        lines = []
        for para in paras:
            for line in para.split('. '):
                line = line.strip()
                if line:
                        if not line.endswith('.'):
                            line += '.'
                        lines.append(line)
        itr+=1
        text = random.choice(lines)
        wpm,acc = typing_test(stdscr, text)
        with open(resource_path(f"results.txt"), "a") as resfile:
            resfile.write(f"Round {itr} - WPM: {wpm:.2f}, Accuracy: {acc:.2f}%\n")

curses.wrapper(main)
