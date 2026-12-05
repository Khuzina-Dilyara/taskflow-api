from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.database import engine
from app.main import app


def test_team_workflow():
    with TestClient(app) as client:

        def create(resource, **fields):
            response = client.post("/v1/" + resource, json=fields)
            assert response.status_code == 201, response.text
            row = response.json()
            url = f"/v1/{resource}/{row['id']}"
            assert client.get(url).json() == row
            assert row in client.get(f"/v1/{resource}").json()
            return row, url

        def change(url, **fields):
            response = client.patch(url, json=fields)
            assert response.status_code == 200
            assert fields.items() <= response.json().items()
            return response.json()

        def delete(url):
            response = client.delete(url)
            assert response.status_code == 204 and response.content == b""
            assert client.get(url).status_code == 404

        key = uuid4().hex
        project, p = create("projects", name=key)
        change(p, description="A")
        change(p, description=None)
        assert client.patch(p, json={"name": None}).status_code == 422
        label, label_url = create("labels", name=key)
        assert client.post("/v1/labels", json={"name": key}).status_code == 409
        change(label_url, color="#223344")
        author, a = create("users", email=key + "@example.org", display_name="Reviewer")
        change(a, role="admin")
        assignee, u = create(
            "users", email="a" + key + "@example.org", display_name="Operator"
        )
        task, t = create(
            "tasks",
            project_id=project["id"],
            title="Review",
            assignee_id=assignee["id"],
            label_id=label["id"],
        )
        edited = change(t, status="done")
        assert edited["updated_at"] > task["updated_at"]
        assert client.patch(t, json={"id": 1}).status_code == 422
        assert client.patch(t, json={"project_id": -1}).status_code == 409
        filters = {"project_id": project["id"], "status": "done"}
        assert client.get("/v1/tasks", params=filters).json() == [edited]
        assert (
            client.get("/v1/tasks", params={**filters, "status": "open"}).json() == []
        )
        fields = {"task_id": task["id"], "author_id": author["id"]}
        _, c = create("comments", **fields, body="Review")
        edited_comment = change(c, body="Complete")
        assert client.get("/v1/comments", params={"task_id": task["id"]}).json() == [
            edited_comment
        ]
        assert client.delete(a).status_code == 409
        delete(u)
        delete(label_url)
        assert client.get(t).json()["assignee_id"] is None
        assert client.get(t).json()["label_id"] is None
        delete(c)
        _, cascade_comment = create("comments", **fields, body="Cascade")
        _, extra = create("tasks", project_id=project["id"], title="Extra")
        delete(extra)
        delete(p)
        assert (
            client.get(t).status_code == client.get(cascade_comment).status_code == 404
        )
        delete(a)


def test_database_constraints():
    assert set(inspect(engine).get_table_names()) == {
        "users",
        "projects",
        "labels",
        "tasks",
        "comments",
        "alembic_version",
    }
    with engine.connect() as conn:
        with pytest.raises(IntegrityError):
            conn.execute(
                text("INSERT INTO labels(name,color) VALUES ('invalid','orange')")
            )
        conn.rollback()
        assert conn.scalar(text("SELECT 1")) == 1
