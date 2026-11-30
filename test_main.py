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


def test_create_task_invalid_title(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.post(
            "/tasks",
            json = {
                "title": "Hi",
                "description": "Title is too short",
                "completed": False
            }
        )
        assert response.status_code == 422

        errors = response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)

def test_create_task_title_too_long(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.post(
            "/tasks",
            json={
                "title": "T" * 101,
                "description": "Title exceeds the maximum length",
                "completed": False,
            },
        )

        assert response.status_code == 422

        errors = response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)


def test_create_task_whitespace_title(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.post(
            "/tasks",
            json = {
                "title": " ",
                "description": "Whitespace-only title should fail validation",
                "completed": False,
            }
        )
        assert response.status_code == 422

        errors = response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)


def test_create_task_description_too_long(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        response = client.post(
            "/tasks",
            json = {
                "title": "Valid task title",
                "description": "D" * 501,
                "completed": False,
            }
        )

        assert response.status_code == 422

        errors = response.json()["detail"]
        assert len(errors) > 0
        assert any("description" in error.get("loc", []) for error in errors)


def test_update_task_invalid_title(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json = {
                "title": "Valid initial title",
                "description": "Valid description",
                "completed": False
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        put_response = client.put(
            f"/tasks/{task_id}",
            json = {
                "title": "Hi",
                "description": "Updated description",
                "completed": True
            }
        )
        assert put_response.status_code == 422

        errors = put_response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)


def test_patch_task_invalid_title(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Valid initial title",
                "description": "Valid description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"title": "Hi"},
        )
        assert patch_response.status_code == 422

        errors = patch_response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)


def test_patch_task_empty_payload(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        payload = {
            "title": "Unchanged task title",
            "description": "Unchanged task description",
            "completed": False,
        }
        create_response = client.post("/tasks", json=payload)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(f"/tasks/{task_id}", json={})
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["id"] == task_id
        assert patched["title"] == payload["title"]
        assert patched["description"] == payload["description"]
        assert patched["completed"] is payload["completed"]

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["id"] == task_id
        assert persisted["title"] == payload["title"]
        assert persisted["description"] == payload["description"]
        assert persisted["completed"] is payload["completed"]


def test_patch_task_description_too_long(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Valid task title",
                "description": "Valid initial description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"description": "D" * 501},
        )
        assert patch_response.status_code == 422

        errors = patch_response.json()["detail"]
        assert len(errors) > 0
        assert any("description" in error.get("loc", []) for error in errors)


def test_patch_task_title_too_long(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Valid task title",
                "description": "Valid description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"title": "T" * 101},
        )
        assert patch_response.status_code == 422

        errors = patch_response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)


def test_patch_task_whitespace_title(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        original_title = "Valid task title"
        create_response = client.post(
            "/tasks",
            json={
                "title": original_title,
                "description": "Valid description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"title": "   "},
        )
        assert patch_response.status_code == 422

        errors = patch_response.json()["detail"]
        assert len(errors) > 0
        assert any("title" in error.get("loc", []) for error in errors)

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200
        assert get_response.json()["title"] == original_title


def test_patch_task_invalid_completed_type(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Boolean validation task",
                "description": "Completed must stay False after invalid PATCH",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"completed": "not-a-boolean"},
        )
        assert patch_response.status_code == 422

        errors = patch_response.json()["detail"]
        assert len(errors) > 0
        assert any("completed" in error.get("loc", []) for error in errors)

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200
        assert get_response.json()["completed"] is False


def test_patch_task_null_description(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Task with initial description",
                "description": "Initial non-empty description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"description": None},
        )
        assert patch_response.status_code == 200
        assert patch_response.json()["description"] is None

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200
        assert get_response.json()["description"] is None


def test_patch_task_empty_description(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Task with initial description",
                "description": "Initial non-empty description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"description": ""},
        )
        assert patch_response.status_code == 200
        assert patch_response.json()["description"] == ""

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200
        assert get_response.json()["description"] == ""


def test_patch_task_completed_true(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        title = "Complete API test suite"
        description = "Verify partial update preserves other fields"
        create_response = client.post(
            "/tasks",
            json={
                "title": title,
                "description": description,
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"completed": True},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["completed"] is True
        assert patched["title"] == title
        assert patched["description"] == description

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["completed"] is True
        assert persisted["title"] == title
        assert persisted["description"] == description


def test_patch_task_completed_false(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        title = "Reopen completed task"
        description = "Ensure explicit False overrides True without dropping other fields"
        create_response = client.post(
            "/tasks",
            json={
                "title": title,
                "description": description,
                "completed": True,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"completed": False},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["completed"] is False
        assert patched["title"] == title
        assert patched["description"] == description

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["completed"] is False
        assert persisted["title"] == title
        assert persisted["description"] == description


def test_patch_task_multiple_fields(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        create_response = client.post(
            "/tasks",
            json={
                "title": "Initial task title",
                "description": "Initial task description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        updated_payload = {
            "title": "Updated task title",
            "description": "Updated task description",
            "completed": True,
        }
        patch_response = client.patch(
            f"/tasks/{task_id}",
            json=updated_payload,
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["title"] == updated_payload["title"]
        assert patched["description"] == updated_payload["description"]
        assert patched["completed"] is True

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["title"] == updated_payload["title"]
        assert persisted["description"] == updated_payload["description"]
        assert persisted["completed"] is True


def test_patch_task_title_only(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        description = "Description that must stay unchanged"
        create_response = client.post(
            "/tasks",
            json={
                "title": "Original task title",
                "description": description,
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        new_title = "Updated task title only"
        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"title": new_title},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["title"] == new_title
        assert patched["description"] == description
        assert patched["completed"] is False

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["title"] == new_title
        assert persisted["description"] == description
        assert persisted["completed"] is False


def test_patch_task_description_only(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        title = "Title that must stay unchanged"
        create_response = client.post(
            "/tasks",
            json={
                "title": title,
                "description": "Original task description",
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        new_description = "Updated task description only"
        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"description": new_description},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["description"] == new_description
        assert patched["title"] == title
        assert patched["completed"] is False

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["description"] == new_description
        assert persisted["title"] == title
        assert persisted["completed"] is False


def test_patch_task_completed_only(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        title = "Title that must stay unchanged"
        description = "Description that must stay unchanged"
        create_response = client.post(
            "/tasks",
            json={
                "title": title,
                "description": description,
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"completed": True},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["completed"] is True
        assert patched["title"] == title
        assert patched["description"] == description

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["completed"] is True
        assert persisted["title"] == title
        assert persisted["description"] == description


def test_patch_task_same_values(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        payload = {
            "title": "Idempotent task title",
            "description": "Idempotent task description",
            "completed": False,
        }
        create_response = client.post("/tasks", json=payload)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json=payload.copy(),
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["title"] == payload["title"]
        assert patched["description"] == payload["description"]
        assert patched["completed"] is False

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["title"] == payload["title"]
        assert persisted["description"] == payload["description"]
        assert persisted["completed"] is False


def test_patch_task_unknown_field(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        original_description = "Original task description"
        create_response = client.post(
            "/tasks",
            json={
                "title": "Initial task title",
                "description": original_description,
                "completed": False,
            },
        )
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        updated_title = "Updated task title"
        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={
                "title": updated_title,
                "priority": "high",
            },
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["title"] == updated_title
        assert patched["description"] == original_description
        assert patched["completed"] is False
        assert "priority" not in patched

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["title"] == updated_title
        assert "priority" not in persisted


def test_patch_task_only_unknown_field(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        payload = {
            "title": "Task before unknown-only PATCH",
            "description": "Description before unknown-only PATCH",
            "completed": False,
        }
        create_response = client.post("/tasks", json=payload)
        assert create_response.status_code == 201
        task_id = create_response.json()["id"]

        patch_response = client.patch(
            f"/tasks/{task_id}",
            json={"priority": "high"},
        )
        assert patch_response.status_code == 200

        patched = patch_response.json()
        assert patched["title"] == payload["title"]
        assert patched["description"] == payload["description"]
        assert patched["completed"] is False
        assert "priority" not in patched

        get_response = client.get(f"/tasks/{task_id}")
        assert get_response.status_code == 200

        persisted = get_response.json()
        assert persisted["title"] == payload["title"]
        assert persisted["description"] == payload["description"]
        assert persisted["completed"] is False
        assert "priority" not in persisted


def test_patch_task_not_found_unknown_field(monkeypatch, tmp_path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DATABASE_PATH", str(test_db))

    with TestClient(app) as client:
        patch_response = client.patch(
            "/tasks/9999",
            json={"priority": "high"},
        )
        assert patch_response.status_code == 404

        body = patch_response.json()
        assert "detail" in body
        assert "not found" in str(body["detail"]).lower()

