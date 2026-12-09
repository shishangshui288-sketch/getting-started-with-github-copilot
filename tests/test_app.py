"""Backend tests for the Mergington High School activities API.

Tests are written in the Arrange-Act-Assert (AAA) pattern and use
FastAPI's TestClient. The in-memory activities database is reset
before every test so tests stay independent of each other.
"""

import copy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)


@pytest.fixture(autouse=True)
def _reset_activities():
    # Arrange: snapshot the seeded activities before the test runs.
    snapshot = copy.deepcopy(activities)
    yield
    # Restore the seeded activities after the test runs.
    activities.clear()
    activities.update(copy.deepcopy(snapshot))


def test_get_activities_returns_all_activities():
    # Arrange: activities are seeded in memory by the app.

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 9
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert "Gym Class" in data
    assert "Soccer Team" in data
    assert "Basketball Club" in data
    assert "Art Club" in data
    assert "Drama Club" in data
    assert "Math Club" in data
    assert "Science Club" in data
    assert data["Chess Club"]["max_participants"] == 12


def test_signup_adds_student_to_activity():
    # Arrange
    email = "newstudent@mergington.edu"
    activity_name = "Chess Club"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert email in response.json()["message"]
    assert email in client.get("/activities").json()[activity_name]["participants"]


def test_signup_rejects_duplicate_student():
    # Arrange: emma@mergington.edu is already signed up for Programming Class.
    email = "emma@mergington.edu"
    activity_name = "Programming Class"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity."


def test_signup_rejects_unknown_activity():
    # Arrange
    email = "newstudent@mergington.edu"

    # Act
    response = client.post(
        "/activities/Nonexistent Club/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_student_from_activity():
    # Arrange: michael@mergington.edu is signed up for Chess Club.
    email = "michael@mergington.edu"
    activity_name = "Chess Club"

    # Act
    response = client.request(
        "DELETE", f"/activities/{activity_name}/unregister", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert email in response.json()["message"]
    assert email not in client.get("/activities").json()[activity_name]["participants"]


def test_unregister_rejects_student_not_signed_up():
    # Arrange: nobody@mergington.edu is not signed up for Chess Club.
    email = "nobody@mergington.edu"
    activity_name = "Chess Club"

    # Act
    response = client.request(
        "DELETE", f"/activities/{activity_name}/unregister", params={"email": email}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is not signed up for this activity."


def test_unregister_rejects_unknown_activity():
    # Arrange
    email = "michael@mergington.edu"

    # Act
    response = client.request(
        "DELETE", "/activities/Nonexistent Club/unregister", params={"email": email}
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_root_redirects_to_static_index():
    # Arrange: the app serves its frontend from /static/index.html.

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"
