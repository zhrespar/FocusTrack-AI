"""
FocusTrack AI - Data Collection Protocol

This file defines the data collection protocol for the FocusTrack AI project.

The system is based on 30-minute productivity sessions.
Before each session starts, the user provides:

1. user_id
2. work_context
3. cognitive_load
4. task_goal

Then, the system records behavioral activity every 5 seconds.

Important privacy note:
This protocol does NOT store actual typed text, passwords, documents,
messages, or private content. It only stores behavioral metadata such as
event counts and activity categories.
"""

from datetime import datetime
from pathlib import Path
import csv
import time


WORK_CONTEXT_OPTIONS = {
    1: {
        "name": "Software Development",
        "description": "Coding, debugging, using VS Code, PyCharm, Terminal, GitHub, Stack Overflow, or documentation."
    },
    2: {
        "name": "Technical Research",
        "description": "Searching technical information, using ChatGPT, Google Scholar, documentation, articles, or Stack Overflow."
    },
    3: {
        "name": "Content Creation",
        "description": "Writing or editing reports, documents, presentations, notes, or academic text."
    },
    4: {
        "name": "Learning & Course Study",
        "description": "Studying course materials, reading PDFs, watching educational videos, or taking notes."
    },
    5: {
        "name": "Data Analysis",
        "description": "Working with Jupyter Notebook, Excel, Google Sheets, Python, pandas, Power BI, or datasets."
    },
    6: {
        "name": "Administrative Work",
        "description": "Managing emails, calendar, documents, planning, or general office tasks."
    }
}


COGNITIVE_LOAD_OPTIONS = {
    1: {
        "name": "Low",
        "description": "Simple or routine task. Low mental effort is required."
    },
    2: {
        "name": "Medium",
        "description": "Moderate task. Some thinking and concentration are required."
    },
    3: {
        "name": "High",
        "description": "Complex task. High concentration, problem-solving, or deep thinking is required."
    }
}


PRODUCTIVITY_CLASSES = {
    1: {
        "name": "Deep Focus",
        "description": "Highly focused session with strong concentration and very low distraction."
    },
    2: {
        "name": "Productive",
        "description": "Generally productive session with acceptable focus and limited distraction."
    },
    3: {
        "name": "Distracted",
        "description": "Work session with noticeable interruptions, context switching, or attention loss."
    },
    4: {
        "name": "Fake Productive",
        "description": "The user appears active but is mostly scrolling, switching tabs, or using unrelated applications."
    }
}


def ask_non_empty_text(prompt):
    """
    Keeps asking the user until a non-empty text is entered.
    """

    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("Invalid input. This field cannot be empty. Please enter a valid value.\n")


def ask_menu_choice(title, options):
    """
    Shows a numbered menu and keeps asking until the user enters a valid option.

    Parameters:
    title: str
        Menu title shown to the user.

    options: dict
        Dictionary where keys are option numbers and values contain
        'name' and 'description'.

    Returns:
    selected_name: str
        The selected option name.
    """

    while True:
        print("\n" + "=" * 60)
        print(title)
        print("=" * 60)

        for number, info in options.items():
            print(f"{number}. {info['name']}")
            print(f"   {info['description']}")

        user_input = input(f"\nPlease select one option between 1 and {len(options)}: ").strip()

        if not user_input.isdigit():
            print("\nInvalid input. Please enter a number, not text.")
            continue

        choice = int(user_input)

        if choice not in options:
            print(f"\nInvalid choice. Please select a number between 1 and {len(options)}.")
            continue

        selected_name = options[choice]["name"]
        print(f"\nSelected: {selected_name}")

        return selected_name


def ask_yes_no(prompt):
    """
    Asks a yes/no question and keeps asking until the user enters y or n.
    """

    while True:
        answer = input(prompt + " (y/n): ").strip().lower()

        if answer in ["y", "yes"]:
            return True

        if answer in ["n", "no"]:
            return False

        print("Invalid input. Please enter 'y' for yes or 'n' for no.")


def start_session_input():
    """
    Collects all required session information from the user.

    The user must enter:
    - user_id
    - work_context
    - cognitive_load
    - task_goal

    The function validates all inputs and does not allow invalid selections.
    """

    print("\n" + "#" * 70)
    print("FocusTrack AI - New Productivity Session")
    print("#" * 70)

    print(
        "\nThis system collects behavioral productivity data during a computer-based work session.\n"
        "Before the session starts, please enter the required session information.\n"
    )

    user_id = ask_non_empty_text("Enter user ID, e.g., U01: ")

    print(
        "\nWork Context Explanation:\n"
        "Work context means the main type of task you will perform during this session.\n"
        "For example, if you are coding, select Software Development.\n"
        "If you are reading articles or searching technical information, select Technical Research.\n"
    )

    work_context = ask_menu_choice(
        title="Select Work Context",
        options=WORK_CONTEXT_OPTIONS
    )

    print(
        "\nCognitive Load Explanation:\n"
        "Cognitive load represents how mentally demanding the task is.\n"
        "Low means easy/routine work.\n"
        "Medium means moderate focus is needed.\n"
        "High means the task requires deep concentration or problem-solving.\n"
    )

    cognitive_load = ask_menu_choice(
        title="Select Cognitive Load",
        options=COGNITIVE_LOAD_OPTIONS
    )

    print(
        "\nTask Goal Explanation:\n"
        "Task goal is a short sentence describing what you plan to do in this session.\n"
        "Examples:\n"
        "- Implement Random Forest model\n"
        "- Read machine learning lecture notes\n"
        "- Analyze dataset in Jupyter Notebook\n"
        "- Write project report introduction\n"
    )

    task_goal = ask_non_empty_text("Enter task goal: ")

    session_info = {
        "user_id": user_id,
        "work_context": work_context,
        "cognitive_load": cognitive_load,
        "task_goal": task_goal,
        "session_start": datetime.now().isoformat(),
        "session_duration_minutes": 30,
        "logging_interval_seconds": 5
    }

    print("\n" + "=" * 60)
    print("Session Information Summary")
    print("=" * 60)

    for key, value in session_info.items():
        print(f"{key}: {value}")

    confirm = ask_yes_no("\nDo you want to start this session?")

    if not confirm:
        print("\nSession cancelled by user.")
        return None

    print("\nSession started successfully.")

    return session_info


def collect_behavioral_features_placeholder():
    """
    Placeholder function for behavioral data collection.

    In a real implementation, this function should collect:

    - typing_count
    - typing_speed
    - mouse_distance
    - mouse_speed
    - scroll_count
    - idle_time
    - active_app
    - app_category
    - tab_switch_count
    - window_switch_count

    Important:
    This function does not store typed text.
    It only stores event counts and behavioral metadata.

    Possible libraries for real implementation:
    - pynput: keyboard and mouse event counting
    - pyautogui: mouse position tracking
    - psutil: process information
    - pyobjc / Quartz: active window detection on macOS
    """

    example_features = {
        "typing_count": 0,
        "typing_speed": 0,
        "mouse_distance": 0,
        "mouse_speed": 0,
        "scroll_count": 0,
        "scroll_intensity": 0,
        "idle_time": 0,
        "idle_ratio": 0,
        "active_app": "Unknown",
        "app_category": "Unknown",
        "tab_switch_count": 0,
        "window_switch_count": 0,
        "context_switch_rate": 0
    }

    return example_features


def ask_session_label():
    """
    Asks the user to label the completed session.

    This label becomes the supervised learning target:
    productivity_class
    """

    print(
        "\nSession Label Explanation:\n"
        "At the end of the session, assign the most appropriate productivity label.\n"
        "This label will be used as the target variable for supervised classification.\n"
    )

    productivity_class = ask_menu_choice(
        title="Select Productivity Class",
        options=PRODUCTIVITY_CLASSES
    )

    return productivity_class


def ask_productivity_score():
    """
    Asks the user to enter a productivity score between 0 and 100.

    This score becomes the regression target:
    productivity_score
    """

    while True:
        score_input = input("\nEnter productivity score between 0 and 100: ").strip()

        if not score_input.isdigit():
            print("Invalid input. Please enter a numeric value between 0 and 100.")
            continue

        score = int(score_input)

        if score < 0 or score > 100:
            print("Invalid score. Please enter a value between 0 and 100.")
            continue

        return score


def run_session_logger(output_path):
    """
    Runs a 30-minute behavioral logging session.

    This function shows the complete session workflow:

    1. Collect session input from user
    2. Start session timer
    3. Record behavioral features every 5 seconds
    4. Save logs to CSV
    5. Ask user for productivity label
    6. Ask user for productivity score
    7. Add targets to the session records
    """

    session_info = start_session_input()

    if session_info is None:
        return

    duration_seconds = session_info["session_duration_minutes"] * 60
    interval_seconds = session_info["logging_interval_seconds"]

    total_records = int(duration_seconds / interval_seconds)

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "timestamp",
        "user_id",
        "work_context",
        "cognitive_load",
        "task_goal",
        "typing_count",
        "typing_speed",
        "mouse_distance",
        "mouse_speed",
        "scroll_count",
        "scroll_intensity",
        "idle_time",
        "idle_ratio",
        "active_app",
        "app_category",
        "tab_switch_count",
        "window_switch_count",
        "context_switch_rate"
    ]

    session_rows = []

    print("\nLogging started.")
    print(f"Duration: {session_info['session_duration_minutes']} minutes")
    print(f"Interval: {interval_seconds} seconds")
    print(f"Expected records: {total_records}")

    for record_index in range(total_records):

        features = collect_behavioral_features_placeholder()

        row = {
            "timestamp": datetime.now().isoformat(),
            "user_id": session_info["user_id"],
            "work_context": session_info["work_context"],
            "cognitive_load": session_info["cognitive_load"],
            "task_goal": session_info["task_goal"],
            **features
        }

        session_rows.append(row)

        print(f"Record {record_index + 1}/{total_records} collected.")

        time.sleep(interval_seconds)

    print("\nSession logging completed.")

    productivity_class = ask_session_label()
    productivity_score = ask_productivity_score()

    for row in session_rows:
        row["productivity_class"] = productivity_class
        row["productivity_score"] = productivity_score

    final_fieldnames = fieldnames + [
        "productivity_class",
        "productivity_score"
    ]

    with open(output_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=final_fieldnames)
        writer.writeheader()
        writer.writerows(session_rows)

    print(f"\nSession data saved successfully to: {output_path}")


if __name__ == "__main__":
    run_session_logger("../data/example_session_log.csv")
