"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pathlib import Path

from db import (
    initialize_db,
    load_activities,
    get_activity_by_name,
    add_participant,
    remove_participant,
    get_participants,
)

app = FastAPI(
    title="Mergington High School API",
    description="API for viewing and signing up for extracurricular activities",
)

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount(
    "/static",
    StaticFiles(directory=current_dir / "static"),
    name="static",
)

# Ensure the local database is initialized before the app serves requests
initialize_db()


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return load_activities()


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    activity = get_activity_by_name(activity_name)
    if activity is None:
        raise HTTPException(status_code=404, detail="Activity not found")

    participants = get_participants(activity["id"])
    if email in participants:
        raise HTTPException(status_code=400, detail="Student is already signed up")

    if len(participants) >= activity["max_participants"]:
        raise HTTPException(status_code=400, detail="Activity is full")

    add_participant(activity["id"], email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    activity = get_activity_by_name(activity_name)
    if activity is None:
        raise HTTPException(status_code=404, detail="Activity not found")

    participants = get_participants(activity["id"])
    if email not in participants:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity",
        )

    remove_participant(activity["id"], email)
    return {"message": f"Unregistered {email} from {activity_name}"}
