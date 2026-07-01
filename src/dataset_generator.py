"""
FocusTrack AI - Real Behavioral Dataset Logger

INSTALLATION:

General:
    pip install pandas pynput psutil

Windows:
    pip install pywin32

macOS:
    pip install pyobjc-framework-Cocoa
    System Settings > Privacy & Security > Accessibility
    Terminal / VS Code / PyCharm için izin ver.

Linux:
    pip install pandas pynput psutil
    sudo apt install xdotool

RUN:
    cd src
    python dataset_generator.py

OUTPUT:
    ../data/raw_behavioral_productivity_dataset_30min_dated.csv

This script creates/appends a real 30-minute behavioral session.
It records keyboard count, mouse movement, scroll count, idle time,
active application, active window title changes, app category,
productivity ratios, focus ratios, baseline deviations, class label,
and productivity score.
"""

from pathlib import Path
from datetime import datetime, timedelta
import platform
import subprocess
import time
import math
import threading
import pandas as pd
from pynput import keyboard, mouse

try:
    import psutil
except ImportError:
    psutil = None


DATA_PATH = Path("../data/raw_behavioral_productivity_dataset_30min_dated.csv")

INTERVAL_SECONDS = 5
SESSION_DURATION_MINUTES = 30
RECORDS_PER_SESSION = int((SESSION_DURATION_MINUTES * 60) / INTERVAL_SECONDS)

PRODUCTIVITY_CLASSES = [
    "Deep Focus",
    "Productive",
    "Distracted",
    "Fake Productive"
]

WORK_CONTEXTS = [
    "Software Development",
    "Technical Research",
    "Content Creation",
    "Learning & Course Study",
    "Data Analysis",
    "Administrative Work"
]

COGNITIVE_LOADS = ["Low", "Medium", "High"]

USER_PERSONAS = [
    "Software Developer",
    "Researcher",
    "Student",
    "Data Analyst",
    "Report Writer",
    "Office Worker"
]

CONTEXT_ALLOWED_APPS = {
    "Software Development": [
        "visual studio code", "code", "vscode", "pycharm", "intellij",
        "terminal", "iterm", "powershell", "cmd", "github", "git",
        "jupyter", "chrome", "safari", "firefox", "chatgpt", "stackoverflow"
    ],
    "Technical Research": [
        "chrome", "safari", "firefox", "edge", "google scholar",
        "chatgpt", "pdf", "preview", "zotero", "notion", "overleaf"
    ],
    "Content Creation": [
        "word", "pages", "google docs", "docs", "powerpoint",
        "canva", "notion", "overleaf", "prism"
    ],
    "Learning & Course Study": [
        "pdf", "preview", "chrome", "safari", "firefox", "youtube",
        "udemy", "coursera", "notion", "word", "powerpoint"
    ],
    "Data Analysis": [
        "jupyter", "python", "excel", "power bi", "tableau",
        "vscode", "visual studio code", "pycharm", "terminal"
    ],
    "Administrative Work": [
        "gmail", "calendar", "drive", "excel", "word", "chrome",
        "safari", "outlook", "mail"
    ]
}

DISTRACTION_APPS = [
    "instagram", "tiktok", "twitter", "x", "facebook", "netflix",
    "youtube shorts", "whatsapp", "telegram", "discord", "reddit"
]


class BehaviorTracker:
    def __init__(self):
        self.key_count = 0
        self.scroll_count = 0
        self.mouse_distance = 0.0
        self.last_mouse_position = None
        self.last_activity_time = time.time()
        self.lock = threading.Lock()

    def on_key_press(self, key):
        with self.lock:
            self.key_count += 1
            self.last_activity_time = time.time()

    def on_mouse_move(self, x, y):
        with self.lock:
            if self.last_mouse_position is not None:
                lx, ly = self.last_mouse_position
                self.mouse_distance += math.sqrt((x - lx) ** 2 + (y - ly) ** 2)
            self.last_mouse_position = (x, y)
            self.last_activity_time = time.time()

    def on_scroll(self, x, y, dx, dy):
        with self.lock:
            self.scroll_count += abs(dy)
            self.last_activity_time = time.time()

    def collect_interval(self):
        with self.lock:
            typing_count = self.key_count
            scroll_count = self.scroll_count
            mouse_distance = self.mouse_distance
            idle_time = min(time.time() - self.last_activity_time, INTERVAL_SECONDS)

            self.key_count = 0
            self.scroll_count = 0
            self.mouse_distance = 0.0

        return {
            "typing_count": typing_count,
            "typing_speed": round(typing_count / INTERVAL_SECONDS, 3),
            "mouse_distance": round(mouse_distance, 3),
            "mouse_speed": round(mouse_distance / INTERVAL_SECONDS, 3),
            "scroll_count": scroll_count,
            "scroll_intensity": round(scroll_count / INTERVAL_SECONDS, 3),
            "idle_time": round(idle_time, 3),
            "idle_ratio": round(idle_time / INTERVAL_SECONDS, 3)
        }


class WindowTracker:
    def __init__(self):
        self.last_app = None
        self.last_title = None

    def get_active_window_info(self):
        system = platform.system()

        if system == "Darwin":
            return self._mac_active_window()

        if system == "Windows":
            return self._windows_active_window()

        if system == "Linux":
            return self._linux_active_window()

        return "Unknown", "Unknown"

    def _mac_active_window(self):
        try:
            script = '''
            tell application "System Events"
                set frontApp to name of first application process whose frontmost is true
                try
                    set winTitle to name of front window of first application process whose frontmost is true
                on error
                    set winTitle to "Unknown"
                end try
            end tell
            return frontApp & "||" & winTitle
            '''
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True,
                timeout=2
            )
            output = result.stdout.strip()
            if "||" in output:
                app, title = output.split("||", 1)
                return app.strip(), title.strip()
        except Exception:
            pass

        return "Unknown", "Unknown"

    def _windows_active_window(self):
        try:
            import win32gui
            import win32process

            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)

            _, pid = win32process.GetWindowThreadProcessId(hwnd)

            if psutil is not None:
                app = psutil.Process(pid).name()
            else:
                app = "Unknown"

            return app, title if title else "Unknown"
        except Exception:
            return "Unknown", "Unknown"

    def _linux_active_window(self):
        try:
            title_result = subprocess.run(
                ["xdotool", "getactivewindow", "getwindowname"],
                capture_output=True,
                text=True,
                timeout=2
            )
            title = title_result.stdout.strip() if title_result.returncode == 0 else "Unknown"

            pid_result = subprocess.run(
                ["xdotool", "getactivewindow", "getwindowpid"],
                capture_output=True,
                text=True,
                timeout=2
            )

            app = "Unknown"
            if pid_result.returncode == 0 and psutil is not None:
                pid = int(pid_result.stdout.strip())
                app = psutil.Process(pid).name()

            return app, title
        except Exception:
            return "Unknown", "Unknown"

    def detect_switches(self, active_app, window_title):
        window_switch = 0
        tab_switch = 0

        if self.last_app is not None and active_app != self.last_app:
            window_switch = 1

        if self.last_title is not None and window_title != self.last_title:
            tab_switch = 1

        self.last_app = active_app
        self.last_title = window_title

        return tab_switch, window_switch


def ask_choice(title, options):
    print("\n" + title)
    print("-" * len(title))

    for i, option in enumerate(options, start=1):
        print(f"{i}. {option}")

    while True:
        value = input("Select option number: ").strip()
        if value.isdigit() and 1 <= int(value) <= len(options):
            return options[int(value) - 1]
        print("Invalid selection. Please try again.")


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def ask_score():
    while True:
        value = input("Enter productivity score between 0 and 100: ").strip()
        if value.isdigit():
            score = int(value)
            if 0 <= score <= 100:
                return score
        print("Invalid score. Please enter a number between 0 and 100.")


def classify_app_for_context(active_app, window_title, work_context):
    combined = f"{active_app} {window_title}".lower()

    for bad in DISTRACTION_APPS:
        if bad in combined:
            return "Distraction"

    allowed = CONTEXT_ALLOWED_APPS.get(work_context, [])

    for app in allowed:
        if app in combined:
            return "Productive_for_Context"

    return "Other"


def get_next_ids(df):
    if df.empty:
        return 1, "S0001"

    next_record_id = int(df["record_id"].max()) + 1

    last_session = str(df["session_id"].dropna().iloc[-1])
    last_number = int(last_session.replace("S", ""))
    next_session_id = f"S{last_number + 1:04d}"

    return next_record_id, next_session_id


def calculate_derived_features(
    raw,
    app_category,
    tab_switch_count,
    window_switch_count,
    baseline_typing_speed,
    baseline_switch_rate
):
    active_time = max(0, INTERVAL_SECONDS - raw["idle_time"])

    if app_category == "Productive_for_Context":
        productive_app_time = active_time
        distraction_app_time = INTERVAL_SECONDS - productive_app_time

    elif app_category == "Distraction":
        productive_app_time = 0
        distraction_app_time = INTERVAL_SECONDS

    else:
        productive_app_time = active_time * 0.5
        distraction_app_time = INTERVAL_SECONDS - productive_app_time

    productive_app_ratio = productive_app_time / INTERVAL_SECONDS
    nonproductive_app_ratio = 1 - productive_app_ratio

    context_switch_rate = ((tab_switch_count + window_switch_count) / INTERVAL_SECONDS) * 60

    focus_duration = productive_app_time if raw["idle_ratio"] < 0.4 else productive_app_time * 0.5
    active_window_duration = active_time

    interaction_frequency = (
        raw["typing_count"]
        + raw["scroll_count"]
        + tab_switch_count
        + window_switch_count
    ) / INTERVAL_SECONDS

    break_count = 1 if raw["idle_time"] >= 4 else 0

    typing_deviation = raw["typing_speed"] - baseline_typing_speed
    switch_deviation = context_switch_rate - baseline_switch_rate

    focus_ratio = focus_duration / INTERVAL_SECONDS
    distraction_ratio = distraction_app_time / INTERVAL_SECONDS

    return {
        "productive_app_time": round(productive_app_time, 3),
        "distraction_app_time": round(distraction_app_time, 3),
        "productive_app_ratio": round(productive_app_ratio, 3),
        "nonproductive_app_ratio": round(nonproductive_app_ratio, 3),
        "tab_switch_count": tab_switch_count,
        "window_switch_count": window_switch_count,
        "context_switch_rate": round(context_switch_rate, 3),
        "focus_duration": round(focus_duration, 3),
        "active_window_duration": round(active_window_duration, 3),
        "interaction_frequency": round(interaction_frequency, 3),
        "break_count": break_count,
        "baseline_typing_speed": round(baseline_typing_speed, 3),
        "typing_deviation_from_baseline": round(typing_deviation, 3),
        "baseline_switch_rate": round(baseline_switch_rate, 3),
        "switch_deviation_from_baseline": round(switch_deviation, 3),
        "focus_ratio": round(focus_ratio, 3),
        "distraction_ratio": round(distraction_ratio, 3)
    }


def main():
    print("\nFocusTrack AI - Real Cross-Platform Behavioral Logger")
    print("=" * 60)

    if DATA_PATH.exists():
        df = pd.read_csv(DATA_PATH)
        print(f"Existing dataset loaded: {DATA_PATH}")
        print(f"Current dataset shape: {df.shape}")
    else:
        df = pd.DataFrame()
        print("No existing dataset found. A new one will be created.")

    user_id = ask_text("Enter user ID, e.g., U21: ")
    user_persona = ask_choice("Select user persona", USER_PERSONAS)
    work_context = ask_choice("Select work context", WORK_CONTEXTS)
    cognitive_load = ask_choice("Select cognitive load", COGNITIVE_LOADS)
    task_goal = ask_text("Enter task goal: ")

    print("\nThe logger will now collect real keyboard, mouse, scroll, active app, and window title data.")
    print("Typed text is NOT stored. Only event counts are stored.")

    input("\nPress ENTER to start the 30-minute session...")

    next_record_id, session_id = get_next_ids(df)
    start_datetime = datetime.now().replace(microsecond=0)

    behavior_tracker = BehaviorTracker()
    window_tracker = WindowTracker()

    keyboard_listener = keyboard.Listener(on_press=behavior_tracker.on_key_press)
    mouse_listener = mouse.Listener(
        on_move=behavior_tracker.on_mouse_move,
        on_scroll=behavior_tracker.on_scroll
    )

    keyboard_listener.start()
    mouse_listener.start()

    rows = []
    typing_samples = []
    switch_samples = []

    try:
        for i in range(RECORDS_PER_SESSION):
            time.sleep(INTERVAL_SECONDS)

            current_time = start_datetime + timedelta(seconds=i * INTERVAL_SECONDS)

            raw = behavior_tracker.collect_interval()

            active_app, window_title = window_tracker.get_active_window_info()
            tab_switch_count, window_switch_count = window_tracker.detect_switches(
                active_app,
                window_title
            )

            app_category = classify_app_for_context(active_app, window_title, work_context)

            current_switch_rate = (
                (tab_switch_count + window_switch_count) / INTERVAL_SECONDS
            ) * 60

            if i < 12:
                typing_samples.append(raw["typing_speed"])
                switch_samples.append(current_switch_rate)

            baseline_typing_speed = (
                sum(typing_samples) / len(typing_samples)
                if typing_samples else raw["typing_speed"]
            )

            baseline_switch_rate = (
                sum(switch_samples) / len(switch_samples)
                if switch_samples else current_switch_rate
            )

            derived = calculate_derived_features(
                raw=raw,
                app_category=app_category,
                tab_switch_count=tab_switch_count,
                window_switch_count=window_switch_count,
                baseline_typing_speed=baseline_typing_speed,
                baseline_switch_rate=baseline_switch_rate
            )

            row = {
                "record_id": next_record_id + i,
                "session_id": session_id,
                "user_id": user_id,
                "user_persona": user_persona,
                "timestamp": current_time.isoformat(timespec="seconds"),
                "date": current_time.date().isoformat(),
                "hour": current_time.hour,
                "minute_of_day": current_time.hour * 60 + current_time.minute,
                "day_of_week": current_time.strftime("%A"),
                "interval_seconds": INTERVAL_SECONDS,
                "session_minute": round((i * INTERVAL_SECONDS) / 60, 2),
                "work_context": work_context,
                "cognitive_load": cognitive_load,
                "task_goal": task_goal,
                "typing_count": raw["typing_count"],
                "typing_speed": raw["typing_speed"],
                "mouse_distance": raw["mouse_distance"],
                "mouse_speed": raw["mouse_speed"],
                "scroll_count": raw["scroll_count"],
                "scroll_intensity": raw["scroll_intensity"],
                "idle_time": raw["idle_time"],
                "idle_ratio": raw["idle_ratio"],
                "active_app": active_app,
                "app_category": app_category,
                "productive_app_time": derived["productive_app_time"],
                "distraction_app_time": derived["distraction_app_time"],
                "productive_app_ratio": derived["productive_app_ratio"],
                "nonproductive_app_ratio": derived["nonproductive_app_ratio"],
                "tab_switch_count": derived["tab_switch_count"],
                "window_switch_count": derived["window_switch_count"],
                "context_switch_rate": derived["context_switch_rate"],
                "focus_duration": derived["focus_duration"],
                "active_window_duration": derived["active_window_duration"],
                "interaction_frequency": derived["interaction_frequency"],
                "break_count": derived["break_count"],
                "baseline_typing_speed": derived["baseline_typing_speed"],
                "typing_deviation_from_baseline": derived["typing_deviation_from_baseline"],
                "baseline_switch_rate": derived["baseline_switch_rate"],
                "switch_deviation_from_baseline": derived["switch_deviation_from_baseline"],
                "focus_ratio": derived["focus_ratio"],
                "distraction_ratio": derived["distraction_ratio"],
                "productivity_class": "",
                "productivity_score": ""
            }

            rows.append(row)

            print(
                f"Record {i + 1}/{RECORDS_PER_SESSION} | "
                f"App: {active_app} | "
                f"Category: {app_category} | "
                f"Keys: {raw['typing_count']} | "
                f"Scroll: {raw['scroll_count']}"
            )

    finally:
        keyboard_listener.stop()
        mouse_listener.stop()

    print("\nSession logging completed.")

    productivity_class = ask_choice("Select final productivity class label", PRODUCTIVITY_CLASSES)
    productivity_score = ask_score()

    for row in rows:
        row["productivity_class"] = productivity_class
        row["productivity_score"] = productivity_score

    new_df = pd.DataFrame(rows)

    if not df.empty:
        missing_columns = [col for col in df.columns if col not in new_df.columns]
        extra_columns = [col for col in new_df.columns if col not in df.columns]

        if missing_columns:
            raise ValueError(f"Missing columns in new data: {missing_columns}")

        if extra_columns:
            new_df = new_df.drop(columns=extra_columns)

        new_df = new_df[df.columns]
        final_df = pd.concat([df, new_df], ignore_index=True)
    else:
        final_df = new_df

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    final_df.to_csv(DATA_PATH, index=False)

    print("\nSaved successfully.")
    print(f"Added records: {len(new_df)}")
    print(f"Final dataset shape: {final_df.shape}")
    print(f"Saved to: {DATA_PATH}")


if __name__ == "__main__":
    main()