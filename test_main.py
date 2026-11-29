import database
from fastapi.testclient import TestClient
from main import app

def test_create_task(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.post(
            "/tasks",
            json = {
                "title": "Test task",
                "description": "Created by an automated test",
                "completed": False,
            },
        )

        assert response.status_code == 201

        data = response.json()
        assert isinstance(data["id"], int)
        assert data["title"] == "Test task"
        assert data["description"] == "Created by an automated test"
        assert data["completed"] is False


def test_get_tasks(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        first_response = client.post(
            "/tasks",
            json = {
                "title": "First task",
                "description": "First test item",
                "completed": False,
            },
        )
        second_response = client.post(
            "/tasks",
            json = {
                "title": "Second task",
                "description": "Second test item",
                "completed": True
            }
        )

        assert first_response.status_code == 201
        assert second_response.status_code == 201

        response = client.get("/tasks")
        assert response.status_code == 200

        tasks = response.json()
        assert len(tasks) == 2
        titles = [task["title"] for task in tasks]
        assert "First task" in titles
        assert "Second task" in titles


def test_get_task_by_id(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        payload = {
            "title": "Single task lookup",
            "description": "Verify GET /tasks/{task_id}",
            "completed": False
        }
        create_response = client.post("/tasks", json=payload)
        assert create_response.status_code == 201

        created = create_response.json()
        task_id = created["id"]

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        fetched = get_response.json()
        assert fetched["id"] == task_id
        assert fetched["title"] == payload["title"]
        assert fetched["description"] == payload["description"]
        assert fetched["completed"] is payload["completed"]


def test_get_task_not_found(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.get("/tasks/999")
        assert response.status_code == 404
        assert response.json() == {"detail": "Task not found"}


def test_update_task(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Initial task title",
                "description": "Initial description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        updated_payload = {
            "title": "Updated task title",
            "description": "Updated description via PUT",
            "completed": True,
        }
        put_response = client.put(f"/tasks/{task_id}", json=updated_payload)
        assert put_response.status_code == 200

        put_data = put_response.json()
        assert put_data["id"] == task_id
        assert put_data["title"] == updated_payload["title"]
        assert put_data["description"] == updated_payload["description"]
        assert put_data["completed"] is updated_payload["completed"]

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["id"] == task_id
        assert persisted["title"] == updated_payload["title"]
        assert persisted["description"] == updated_payload["description"]
        assert persisted["completed"] is updated_payload["completed"]


def test_update_task_not_found(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.put(
            "/tasks/999",
            json={
                "title": "Nonexistent task",
                "description": "Should return 404",
                "completed": False,
            },
        )
        assert response.status_code == 404
        assert response.json() == {"detail": "Task not found"}


def test_patch_task(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        payload = {
            "title": "Patchable task",
            "description": "Original description stays intact",
            "completed": False,
        }
        create_response = client.post("/tasks", json=payload)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"completed": True},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["id"] == task_id
        assert patched["completed"] is True
        assert patched["title"] == payload["title"]
        assert patched["description"] == payload["description"]

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["id"] == task_id
        assert persisted["completed"] is True
        assert persisted["title"] == payload["title"]
        assert persisted["description"] == payload["description"]


def test_patch_task_not_found(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.patch(
            "/tasks/999",
            json={"completed": True},
        )
        assert response.status_code == 404
        assert response.json() == {"detail": "Task not found"}


def test_delete_task(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Task to delete",
                "description": "Will be removed by DELETE test",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        delete_response = client.delete(f"/tasks/{task_id}")
        assert delete_response.status_code == 200
        assert delete_response.json() == {
            "message": f"Task {task_id} deleted successfully"
        }

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 404
        assert get_response.json() == {"detail": "Task not found"}


def test_delete_task_not_found(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.delete("/tasks/999")
        assert response.status_code == 404
        assert response.json() == {"detail": "Task not found"}

