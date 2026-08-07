from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "activities.db"

DEFAULT_ACTIVITIES: dict[str, dict[str, Any]] = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"],
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"],
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"],
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"],
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"],
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"],
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"],
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"],
    },
}


def get_connection() -> sqlite3.Connection:
    """Return a SQLite connection to the activities database."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db() -> None:
    """Create the activity and participant tables and seed default data."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                schedule TEXT NOT NULL,
                max_participants INTEGER NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS participants (
                id INTEGER PRIMARY KEY,
                activity_id INTEGER NOT NULL,
                email TEXT NOT NULL,
                UNIQUE(activity_id, email),
                FOREIGN KEY(activity_id) REFERENCES activities(id) ON DELETE CASCADE
            )
            """
        )

        existing = conn.execute("SELECT 1 FROM activities LIMIT 1").fetchone()
        if existing:
            return

        for name, activity in DEFAULT_ACTIVITIES.items():
            cursor = conn.execute(
                "INSERT INTO activities (name, description, schedule, max_participants) VALUES (:name, :description, :schedule, :max_participants)",
                {
                    "name": name,
                    "description": activity["description"],
                    "schedule": activity["schedule"],
                    "max_participants": activity["max_participants"],
                },
            )
            activity_id = cursor.lastrowid
            conn.executemany(
                "INSERT INTO participants (activity_id, email) VALUES (?, ?)",
                [(activity_id, email) for email in activity["participants"]],
            )


def load_activities() -> dict[str, dict[str, Any]]:
    """Load all activities and their participants from the database."""
    with get_connection() as conn:
        activities = {}
        rows = conn.execute(
            "SELECT id, name, description, schedule, max_participants FROM activities ORDER BY name"
        ).fetchall()
        for row in rows:
            activities[row["name"]] = {
                "description": row["description"],
                "schedule": row["schedule"],
                "max_participants": row["max_participants"],
                "participants": get_participants(row["id"]),
            }
        return activities


def get_activity_by_name(name: str) -> sqlite3.Row | None:
    """Return the activity row for the given activity name."""
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, name, description, schedule, max_participants FROM activities WHERE name = :name",
            {"name": name},
        ).fetchone()


def get_participants(activity_id: int) -> list[str]:
    """Return all participant emails for the given activity."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT email FROM participants WHERE activity_id = :activity_id ORDER BY email",
            {"activity_id": activity_id},
        ).fetchall()
        return [row["email"] for row in rows]


def add_participant(activity_id: int, email: str) -> None:
    """Add a participant to the specified activity."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO participants (activity_id, email) VALUES (:activity_id, :email)",
            {"activity_id": activity_id, "email": email},
        )
        conn.commit()


def remove_participant(activity_id: int, email: str) -> None:
    """Remove a participant from the specified activity."""
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM participants WHERE activity_id = :activity_id AND email = :email",
            {"activity_id": activity_id, "email": email},
        )
        conn.commit()
