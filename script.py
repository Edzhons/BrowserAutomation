import threading, pyautogui, keyboard, time, os, sys, requests, cv2
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from tkinter import filedialog, messagebox
import numpy as np
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pytz

# Pacific Time zone (requires tzdata)
_PT = ZoneInfo("America/Los_Angeles")

def get_priority_interval():
    """
    Returns a random float interval (seconds) with:
      • Morning (06:00–10:00): four 10-min windows per hour (0–10,15–25,30–40,45–55) at 8–10 s, else 20–40 s
      • Day     (10:00–18:00): three 10-min windows per hour (0–10,30–40,50–60) at 10–30 s, else 45–60 s
      • Night   (18:00–06:00): same windows as Day at 40–60 s, else 120–240 s
    """
    now = datetime.now(_PT)
    h = now.hour
    m = now.minute + now.second/60

    if 6 <= h < 10:
        in_window = (
            (0  <= m < 10) or
            (15 <= m < 25) or
            (30 <= m < 40) or
            (45 <= m < 55)
        )
        if in_window:
            return round(random.uniform(8.0, 10.0), 1)
        else:
            return round(random.uniform(20.0, 40.0), 1)

    elif 10 <= h < 18:
        in_window = (
            (0  <= m < 10) or
            (30 <= m < 40) or
            (50 <= m < 60)
        )
        if in_window:
            return round(random.uniform(10.0, 30.0), 1)
        else:
            return round(random.uniform(45.0, 60.0), 1)

    else:
        in_window = (
            (0  <= m < 10) or
            (30 <= m < 40) or
            (50 <= m < 60)
        )
        if in_window:
            return round(random.uniform(40.0, 60.0), 1)
        else:
            return round(random.uniform(120.0, 240.0), 1)

# https://sonia.very.cat/nf/zeo/

EMAIL = "EMAIL_HERE"
PASSWORD = "PASSWORD_HERE"
CLICK_FREQUENCY = 10  # seconds between "get new tasks" button clicks
DISCORD_CHECK_FREQUENCY = 5  # seconds to check for new Discord messages
FAST_CLICK_DURATION = 30  # seconds to enable fast click mode after a new Discord message
TELEGRAM_TOKEN = "TELEGRAM_TOKEN_HERE"
TELEGRAM_CHAT_ID = "TELEGRAM_CHAT_ID_HERE"

click_randomly = True  # whether to click on places where the accept button might be, if a screen change is detected
discordCheck = False # wether to check for new discord messages, therefore activating faster clicking mode

CONFIG_LOADED = False
CONFIG = {
    "email": EMAIL,    # fallback defaults
    "password": PASSWORD,
    "click_frequency": CLICK_FREQUENCY,
    "discord_check_frequency": DISCORD_CHECK_FREQUENCY,
    "fast_click_duration": FAST_CLICK_DURATION,
    "telegram_token": TELEGRAM_TOKEN,
    "telegram_chat_id": TELEGRAM_CHAT_ID,
    "start_time": "06:00",  # Default: 6 AM
    "end_time": "13:00",    # Default: 1 PM
    "timezone": "America/Los_Angeles"
}

CONFIDENCE = 0.8
bot_running = False
program_running = True
LOG_QUEUE = []
fast_click_mode = False
start_time = time.time()
MAIN_LINK = "contentloc.netflixstudios.com/assigned"
fast_mode_until = 0

def log(msg):
    LOG_QUEUE.append(msg)

def resource_path(relative_path):
    try: base_path = sys._MEIPASS
    except: base_path = os.path.abspath(".")
    return os.path.join(base_path, "img", relative_path)

def load_config_file():
    global CONFIG_LOADED, CONFIG
    global EMAIL, PASSWORD, CLICK_FREQUENCY, DISCORD_CHECK_FREQUENCY
    global FAST_CLICK_DURATION, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

    script_dir = os.path.dirname(os.path.abspath(__file__))  # Get script folder
    file_path = filedialog.askopenfilename(
        initialdir=script_dir,
        filetypes=[("Text files", "*.txt")]
    )

    if not file_path:
        return

    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                # Remove inline comments (anything after '#')
                line = line.split('#', 1)[0].strip()

                if not line:  # skip empty lines after removing comments
                    continue

                if "=" in line:
                    key, val = line.split("=", 1)
                    val = val.strip().strip('"').strip("'")  # remove surrounding quotes
                    CONFIG[key.strip()] = val


        CONFIG["click_frequency"] = int(CONFIG["click_frequency"])
        CONFIG["discord_check_frequency"] = int(CONFIG["discord_check_frequency"])
        CONFIG["fast_click_duration"] = int(CONFIG["fast_click_duration"])
        CONFIG["start_time"] = CONFIG.get("start_time", "06:00")
        CONFIG["end_time"] = CONFIG.get("end_time", "13:00")
        CONFIG["timezone"] = CONFIG.get("timezone", "America/Los_Angeles")

        # Update global values
        EMAIL = CONFIG["email"]
        PASSWORD = CONFIG["password"]
        CLICK_FREQUENCY = int(CONFIG["click_frequency"])
        DISCORD_CHECK_FREQUENCY = int(CONFIG["discord_check_frequency"])
        FAST_CLICK_DURATION = int(CONFIG["fast_click_duration"])
        TELEGRAM_TOKEN = CONFIG["telegram_token"]
        TELEGRAM_CHAT_ID = CONFIG["telegram_chat_id"]

        CONFIG_LOADED = True
        log("[CONFIG] Successfully loaded config file.")
        safe_button_state(start_button, 'normal')

    except Exception as e:
        messagebox.showerror("Error", f"Failed to load config: {e}")
        log(f"[CONFIG] Error loading config: {e}")

def is_within_time_window():
    try:
        tz = pytz.timezone(CONFIG["timezone"])
        now = datetime.now(tz)
        current_minutes = now.hour * 60 + now.minute

        start_hour, start_minute = map(int, CONFIG["start_time"].split(":"))
        end_hour, end_minute = map(int, CONFIG["end_time"].split(":"))
        start_minutes = start_hour * 60 + start_minute
        end_minutes = end_hour * 60 + end_minute

        if start_minutes <= end_minutes:
            # Standard case (same-day window)
            return start_minutes <= current_minutes <= end_minutes
        else:
            # Cross-midnight case (e.g. 21:00 → 03:00)
            return current_minutes >= start_minutes or current_minutes <= end_minutes

    except Exception as e:
        log(f"[TIME CHECK ERROR] {e}")
        return True  # Fail open

def log_time_status(start_hour, start_minute, end_hour, end_minute, timezone_str="America/Los_Angeles"):
    now_utc = datetime.utcnow().replace(tzinfo=pytz.utc)
    target_tz = pytz.timezone(timezone_str)
    now_local = now_utc.astimezone(target_tz)

    start_time = target_tz.localize(datetime(now_local.year, now_local.month, now_local.day, start_hour, start_minute, 0))
    end_time = target_tz.localize(datetime(now_local.year, now_local.month, now_local.day, end_hour, end_minute, 0))

    if end_time <= start_time:
        end_time += timedelta(days=1)

    log(f"[BOT] System time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    log(f"[BOT] Local time ({timezone_str}): {now_local.strftime('%Y-%m-%d %H:%M:%S')}")
    log(f"[BOT] Automation window: {start_hour:02}:{start_minute:02} - {end_hour:02}:{end_minute:02} ({timezone_str})")

    if now_local < start_time:
        delta = start_time - now_local
        log(f"[BOT] Outside time window. Will start in {str(delta).split('.')[0]}")
    elif now_local >= end_time:
        next_start = start_time + timedelta(days=1)
        delta = next_start - now_local
        log(f"[BOT] Past today's window. Next start in {str(delta).split('.')[0]}")
    else:
        log("[BOT] Within allowed time window. Starting automation...")

    log("============================================================")


def click_image(image_path, timeout=30, click_delay=0.1, confidence=CONFIDENCE):
    start_time = time.time()
    while time.time() - start_time < timeout:
        if not should_continue():
            return False
        try:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
            pyautogui.click(location, duration=random.uniform(0.1, 0.3))
            time.sleep(click_delay)
            return True
        except Exception:
            print(f"[WARN] Couldn't click on {image_path}")
            time.sleep(0.1)
    print(f"[WARN] Couldn't find {image_path}")
    return False

def hover_image(image_path, timeout=5, confidence=CONFIDENCE):
    start_time = time.time()
    while time.time() - start_time < timeout:
        if not should_continue():
            return False
        try:
            location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
            pyautogui.moveTo(location, duration=random.uniform(0.1, 0.3))
            return True
        except Exception:
            print(f"[WARN] Couldn't hover over {image_path}")
            time.sleep(0.1)
    print(f"[WARN] Couldn't find {image_path}")
    return False

def safe_locate_center(image_path, confidence=CONFIDENCE, grayscale=False):
    try:
        location = pyautogui.locateCenterOnScreen(image_path, confidence=confidence, grayscale=grayscale)
        return location  # returns (x, y) or None if not found
    except Exception as e:
        print(f"[ERROR] Can't locate {image_path}: {e}")
        return None

def send_telegram_photo(image, caption=""):
    try:
        url = f"https://api.telegram.org/bot{CONFIG['telegram_token']}/sendPhoto"
        _, img_encoded = cv2.imencode('.jpg', image)
        files = {'photo': ('image.jpg', img_encoded.tobytes(), 'image/jpeg')}
        data = {
            'chat_id': CONFIG["telegram_chat_id"],
            'caption': caption
        }
        response = requests.post(url, files=files, data=data)
        response.raise_for_status()
    except Exception as e:
        print(f"Telegram photo error: {e}")

def capture_region(x, y, width, height):
    screenshot = pyautogui.screenshot(region=(x, y, width, height))  # Returns a PIL image
    return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)     # Convert to OpenCV format

def region_to_array(region):
    img = pyautogui.screenshot(region=region)
    return np.array(img)

def has_changed(prev_img, curr_img, threshold=20):
    diff = np.abs(curr_img.astype(int) - prev_img.astype(int))
    return np.mean(diff) > threshold

def watch_discord():
    global fast_click_mode, fast_mode_until
    # Define Discord message region
    WATCH_REGION = (1334, 90, 550, 812)  # The discord message area

    prev_img = region_to_array(WATCH_REGION)

    while program_running:
        curr_img = region_to_array(WATCH_REGION)
        if has_changed(prev_img, curr_img):
            log("[DISCORD] Detected new message!")
            fast_mode_until = time.time() + CONFIG["fast_click_duration"]
            prev_img = curr_img

        fast_click_mode = time.time() < fast_mode_until

        if fast_click_mode:
            print("[DISCORD] Fast click mode activated!")
            pass
        else:
            print("[DISCORD] Fast click mode not active.")
            pass

        time.sleep(CONFIG["discord_check_frequency"])

def should_continue():
    return bot_running and is_within_time_window()

def automation():
    count = 0
    print("[BOT] Starting automation...")

    while bot_running and (time.time() - start_time ):
        if not should_continue():
            log("[BOT] Outside allowed time window or manually stopped.")
            break
        count += 1

        log(f"[BOT] Running the automation {count} time...")

        current_screen = detect_current_screen()
        log(f"[BOT] Detected screen: {current_screen}")

        if current_screen == "login":
            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            if not enter_credentials(): return
            
            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            if not handle_otp(): return

            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            if not wait_for_account_load(): return
            
            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            handle_tasks()

        elif current_screen == "otp":
            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            if not handle_otp(): return

            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            if not wait_for_account_load(): return

            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            handle_tasks()

        elif current_screen == "logged_in":

            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            if not wait_for_account_load(): return
            
            if not should_continue():
                log("[BOT] Outside allowed time window or manually stopped.")
                break
            handle_tasks()
    log("[BOT] Max runtime reached or stopped manually.")

def detect_current_screen():
    while True:
        if (safe_locate_center(resource_path("startPage.png")) or
            safe_locate_center(resource_path("startPage2.png")) or
            safe_locate_center(resource_path("startPage3.png")) or
            safe_locate_center(resource_path("startPage4.png")) or
            safe_locate_center(resource_path("startPage5.png"))):
            return "login"
        elif safe_locate_center(resource_path("otpScreen.png")):
            return "otp"
        elif safe_locate_center(resource_path("accLoaded.png")):
            return "logged_in"
        elif safe_locate_center(resource_path("getNewTasksPage.png")):
            return "tasks"
        
        time.sleep(1)  # Avoid busy-waiting

def wait_for_login_screen():
    log("[BOT] Waiting for login screen...")
    while (safe_locate_center(resource_path("startPage.png")) is None and
           safe_locate_center(resource_path("startPage2.png")) is None and
           safe_locate_center(resource_path("startPage3.png")) is None and
           safe_locate_center(resource_path("startPage4.png")) is None and
           safe_locate_center(resource_path("startPage5.png")) is None and bot_running):
        if not should_continue(): return False
        time.sleep(0.5)
    return bot_running


def enter_credentials():
    log("[BOT] Logging in...")

    if click_image(resource_path("username.png"), timeout=3, click_delay=2):
        log("[BOT] Entering username...")
        pyautogui.write(CONFIG["email"], interval=0.1)

    if not bot_running and not should_continue(): return False
    if click_image(resource_path("continue.png"), timeout=2, click_delay=2):
        log("[BOT] Found the continue button, clicking it")
    else:
        keyboard.press_and_release('enter')

    if click_image(resource_path("password.png"), timeout=3, click_delay=2):
        log("[BOT] Entering password...")
        pyautogui.write(CONFIG["password"], interval=0.1)

    if not bot_running and not should_continue(): return False
    if click_image(resource_path("continue.png"), timeout=2, click_delay=2):
        log("[BOT] Found the continue button, clicking it")
    else:
        keyboard.press_and_release('enter')

    return bot_running


def handle_otp():
    log("[BOT] Switching to OTP tab...")
    click_image(resource_path("OTP.png"), click_delay=1)
    keyboard.press_and_release('f5')
    pyautogui.moveTo(28, 142, duration=random.uniform(0.1, 0.3))  # Move to the OTP code

    time.sleep(0.5)
    while not safe_locate_center(resource_path("pageReload.png")) and bot_running and should_continue():
        log("[BOT] Waiting for OTP refresh...")
        time.sleep(1)

    pyautogui.doubleClick()
    time.sleep(0.5)
    
    keyboard.press_and_release('ctrl+c')
    time.sleep(0.5)

    if not bot_running and not should_continue(): return False
    log("[BOT] Pasting OTP...")
    click_image(resource_path("NETFLIX.png"), click_delay=1)
    click_image(resource_path("otpField.png"), click_delay=1)
    keyboard.press_and_release('ctrl+v')
    time.sleep(0.5)
    if click_image(resource_path("authenticate.png"), timeout=2, click_delay=2):
        log("[BOT] Found the authenticate button, clicking it")
    else:
        keyboard.press_and_release('enter')

    return bot_running


def wait_for_account_load():
    while not safe_locate_center(resource_path("accLoaded.png")) and should_continue():
        if safe_locate_center(resource_path("tooManyRedirects.png")) or safe_locate_center(resource_path("unauthorized.png")):
            click_image(resource_path("netflixstudios.png"), timeout=3, click_delay=1)
            pyautogui.write(MAIN_LINK, interval=0.1)
            keyboard.press_and_release('enter')
            time.sleep(2)
        log("[BOT] Waiting for account to log in...")
        time.sleep(1)
    return bot_running


def handle_tasks():
    while should_continue():
        if safe_locate_center(resource_path("getNewTasksPage.png")):
            break
        elif click_image(resource_path("getNewTasks.png"), click_delay=1):
            log("[BOT] Logged in, checking for new tasks...")
        time.sleep(0.5)

    task_region = (567, 117, 330, 856)
    prev_img = capture_region(*task_region)

    while safe_locate_center(resource_path("accLoaded.png")) and should_continue():
        accepted = False

        if (click_image(resource_path("accept.png"), timeout=1, click_delay=2) or
            click_image(resource_path("acceptSeason.png"), timeout=1, click_delay=2)):
            task_img = capture_region(*task_region)

            if safe_locate_center(resource_path("taskError.png")):
                click_image(resource_path("dismiss.png"), timeout=3, click_delay=1)
                log("[BOT] Task error detected, dismissed it.")
            else:
                log("[BOT] Task accepted (via button)!")
                send_telegram_photo(task_img, caption="✅ New task accepted!")

        else:
            # No button found — check for screen changes as fallback
            curr_img = capture_region(*task_region)
            if has_changed(prev_img, curr_img, threshold=20):
                log("[BOT] Detected screen change — possible new task!")
                send_telegram_photo(curr_img, caption="⚠️ Screen changed! Possibly a new task?")
                accepted = True
            prev_img = curr_img  # Update for next loop

        if accepted:
            time.sleep(1.5)  # Give some breathing room before retrying
            if click_randomly:
                pyautogui.click(704, 789, duration=random.uniform(0.2, 0.6))  # Possible places to click, where the accept button "might be"
                pyautogui.click(728, 878, duration=random.uniform(0.2, 0.6))
                pyautogui.click(690, 871, duration=random.uniform(0.2, 0.6))
                pyautogui.click(715, 921, duration=random.uniform(0.2, 0.6))
                pyautogui.click(459, 848, duration=random.uniform(0.2, 0.6))
            accepted = False  # Reset for next iteration

        if click_image(resource_path("getNewTasks.png"), timeout=3, click_delay=0.1):
            random_x = random.randint(0, 960)
            random_y = random.randint(0, 540)

            if fast_click_mode:
                log("[BOT] Fast mode: trying quickly...")
                # pick a random easing curve for more human-like motion
                tween = random.choice([
                    pyautogui.easeInQuad,
                    pyautogui.easeOutQuad,
                    pyautogui.easeInOutQuad
                ])
                duration = random.uniform(0.2, 0.5)
                pyautogui.moveTo(random_x, random_y, duration=duration, tween=tween)
                time.sleep(0.1)
            else:
                # priority-and-time-segment–based delay
                delay = get_priority_interval()
                log(f"[BOT] Normal mode: waiting... (retrying after {delay} sec based on priority windows)")

                # pick a random easing curve for more human-like motion
                tween = random.choice([
                    pyautogui.easeInQuad,
                    pyautogui.easeOutQuad,
                    pyautogui.easeInOutQuad
                ])
                duration = random.uniform(0.4, 0.9)

                # move cursor using the chosen easing function
                pyautogui.moveTo(random_x, random_y, duration=duration, tween=tween)
                time.sleep(delay)
        else:
            log("[BOT] can't see the getNewTasks button...")

        # Session expired and 2fa auth logic here...
        if safe_locate_center(resource_path("secureAccount.png")):
            log("[BOT] Got <Secure Account> popup, refreshing the page")
            keyboard.press_and_release('f5')

        if safe_locate_center(resource_path("sessionExpired.png")):
            log("[BOT] Current session for the account expired.")
            log("[BOT] Trying to click <login>.")
            click_image(resource_path("login.png"), timeout=3, click_delay=1)
            break

# --- Background listener & run loop ---
def key_listener():
    global bot_running, program_running
    while program_running:
        if keyboard.is_pressed('f8') and CONFIG_LOADED:
            if not bot_running:
                bot_running = True
                log("[GUI] Triggered automation (F8)")
                safe_button_state(stop_button, 'normal')
                safe_button_state(start_button, 'disabled')
                safe_button_state(load_button, 'disabled')
                time.sleep(0.5)
        elif keyboard.is_pressed('f6') and CONFIG_LOADED and bot_running:
            if bot_running:
                bot_running = False
                safe_button_state(stop_button, 'disabled')
                safe_button_state(start_button, 'normal')
                safe_button_state(load_button, 'normal')
                log("[GUI] Bot manually stopped (F6)")
                time.sleep(0.5)
        time.sleep(0.3)

def main_loop():
    global bot_running, program_running, automation_thread
    automation_thread = None
    while program_running:
        if bot_running:
            if is_within_time_window():
                if automation_thread is None or not automation_thread.is_alive():
                    log("[GUI] Running automation in new thread")
                    automation_thread = threading.Thread(target=automation, daemon=True)
                    automation_thread.start()
            else:
                start_hour, start_minute = map(int, CONFIG["start_time"].split(":"))
                end_hour, end_minute = map(int, CONFIG["end_time"].split(":"))
                log_time_status(start_hour, start_minute, end_hour, end_minute, CONFIG["timezone"])
                time.sleep(60)
        else:
            time.sleep(0.5)

# --- GUI setup ---
def start_automation():
    global bot_running, start_time
    if not CONFIG_LOADED:
        log("[GUI] Cannot start — config not loaded.")
        messagebox.showwarning("Warning", "Please load the config file first.")
        return

    def wait_until_window():
        tz = pytz.timezone(CONFIG["timezone"])
        now = datetime.now(tz)

        start_hour, start_minute = map(int, CONFIG["start_time"].split(":"))
        end_hour, end_minute = map(int, CONFIG["end_time"].split(":"))

        today_start = tz.localize(datetime(now.year, now.month, now.day, start_hour, start_minute))
        today_end = tz.localize(datetime(now.year, now.month, now.day, end_hour, end_minute))

        if today_end <= today_start:
            # Cross-midnight window (e.g., 21:00–03:00)
            if now >= today_start:
                return  # Already inside window
            elif now < today_end:
                return  # Still inside window (early AM)
            else:
                delta = (today_start - now).total_seconds()
        else:
            # Normal case
            if now >= today_start and now <= today_end:
                return  # Inside window
            elif now < today_start:
                delta = (today_start - now).total_seconds()
            else:
                # Past today’s window — schedule for tomorrow
                tomorrow_start = today_start + timedelta(days=1)
                delta = (tomorrow_start - now).total_seconds()

        h, rem = divmod(int(delta), 3600)
        m, s = divmod(rem, 60)
        log("============================================================")
        log(f"[TIME] Now: {now.strftime('%H:%M')} | Start: {start_hour:02}:{start_minute:02} | End: {end_hour:02}:{end_minute:02}")
        log(f"[BOT] Waiting until start time: {start_hour:02}:{start_minute:02} ({CONFIG['timezone']})")
        log(f"[BOT] Sleeping for {h:02}:{m:02}:{s:02} (HH:MM:SS)")
        log("============================================================")
        time.sleep(delta)

    def start_bot_after_wait():
        wait_until_window()

        # Set flag to run the bot
        global bot_running, start_time
        bot_running = True
        start_time = time.time()
        log(f"[GUI] Started automation after waiting")
        safe_button_state(stop_button, 'normal')
        safe_button_state(start_button, 'disabled')
        safe_button_state(load_button, 'disabled')

        if discordCheck:
            threading.Thread(target=watch_discord, daemon=True).start()

    threading.Thread(target=start_bot_after_wait, daemon=True).start()

def stop_bot():
    global bot_running
    if bot_running:
        bot_running = False
        safe_button_state(stop_button, 'disabled')
        safe_button_state(start_button, 'normal')
        safe_button_state(load_button, 'normal')
        log("[GUI] Manual stop")

def close_app():
    global program_running, bot_running
    program_running = False
    bot_running = False
    root.destroy()

root = tk.Tk()
root.title("Netflix bot")
root.attributes('-topmost', True)
root.resizable(True, True)

start_button = tk.Button(root, text="Start (F8)", command=start_automation, width=20, state='disabled')
stop_button = tk.Button(root, text="Stop (F6)", command=stop_bot, width=20, state='disabled')
load_button = tk.Button(root, text="Load Config", command=load_config_file, width=20)
quit_button = tk.Button(root, text="Quit", command=close_app, width=20)

load_button.grid(row=0, column=0, padx=5, pady=5)
start_button.grid(row=1, column=0, padx=5, pady=5)
stop_button.grid(row=2, column=0, padx=5, pady=5)
quit_button.grid(row=3, column=0, padx=5, pady=5)

log_box = ScrolledText(root, width=60, height=7, state='disabled', bg='#222', fg='#eee', font=('Consolas',10))
log_box.grid(row=0, column=1, rowspan=4, padx=5, pady=5)

timer_label = tk.Label(root, text="Runtime: 00:00:00", font=("Consolas", 10), fg="#0f0", bg="#000")
timer_label.grid(row=4, column=1, padx=5, pady=(0, 5), sticky="w")

def update_log():
    if LOG_QUEUE:
        log_box.config(state='normal')
        while LOG_QUEUE:
            log_box.insert(tk.END, LOG_QUEUE.pop(0) + "\n")
            log_box.see(tk.END)
        log_box.config(state='disabled')
        
    root.after(250, update_log)

def update_timer():
    if bot_running:
        elapsed = int(time.time() - start_time)
        hrs, rem = divmod(elapsed, 3600)
        mins, secs = divmod(rem, 60)
        timer_label.config(text=f"Runtime: {hrs:02}:{mins:02}:{secs:02}")
    else:
        timer_label.config(text="Runtime: 00:00:00")
    root.after(1000, update_timer)

def safe_button_state(button, state):
    root.after(0, lambda: button.config(state=state))

# --- Threads start ---
threading.Thread(target=key_listener, daemon=True).start()
threading.Thread(target=main_loop, daemon=True).start()

# --- Run GUI ---
root.after(100, update_log)
root.after(1000, update_timer)
root.mainloop()
