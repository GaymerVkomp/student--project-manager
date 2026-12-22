"""Integration tests of the real web routes, permissions and persistent storage."""

import re
import sqlite3

import pytest

from app.main import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(
        {"TESTING": True, "DATABASE": str(tmp_path / "test.sqlite3"), "SECRET_KEY": "test-key"}
    )


def submit(client, path, **data):
    if not client.get_cookie("session"):
        client.get("/login")
    with client.session_transaction() as state:
        csrf = state.get("csrf_token")
    if not csrf:
        client.get("/login")
        with client.session_transaction() as state:
            csrf = state["csrf_token"]
    return client.post(path, data={"csrf_token": csrf, **data}, follow_redirects=True)


def register(client, name, email):
    return submit(client, "/register", username=name, email=email, password="secure-test-123")


def login(client, email, password="secure-test-123"):
    return submit(client, "/login", email=email, password=password)


def create_project(client):
    response = submit(client, "/projects", name="Курсовая работа", description="Описание")
    assert response.status_code == 200
    assert "Курсовая работа" in response.get_data(as_text=True)
    return response


def account(app, name, email):
    client = app.test_client()
    register(client, name, email)
    login(client, email)
    return client


def test_registration_login_profile_and_password_hash(app):
    client = app.test_client()
    assert client.get("/projects").status_code == 302
    assert "Учётная запись создана" in register(client, "Ткач", "a@example.com").get_data(
        as_text=True
    )
    assert "уже зарегистрирована" in register(client, "Ткач", "A@example.com").get_data(
        as_text=True
    )
    assert "Неверная" in login(client, "a@example.com", "wrong").get_data(as_text=True)
    assert "Мои проекты" in login(client, "a@example.com").get_data(as_text=True)
    assert "a@example.com" in client.get("/profile").get_data(as_text=True)
    with sqlite3.connect(app.config["DATABASE"]) as connection:
        password_hash = connection.execute("SELECT password_hash FROM users").fetchone()[0]
        assert password_hash != "secure-test-123"
    submit(client, "/logout")
    assert client.get("/profile").status_code == 302


def test_project_validation_permissions_and_edit(app):
    owner = account(app, "Владелец", "owner@example.com")
    outsider = account(app, "Посторонний", "out@example.com")
    assert "Название проекта" in submit(owner, "/projects", name=" ", description="").get_data(
        as_text=True
    )
    create_project(owner)
    assert "Курсовая работа" in owner.get("/projects").get_data(as_text=True)
    assert "Курсовая работа" not in outsider.get("/projects").get_data(as_text=True)
    assert outsider.get("/projects/1/tasks").status_code == 404
    assert submit(outsider, "/projects/1/edit", name="Hack").status_code == 404
    assert "Новое название" in submit(
        owner, "/projects/1/edit", name="Новое название", description="Обновлено"
    ).get_data(as_text=True)


def test_members_roles_and_removal(app):
    owner = account(app, "Владелец", "owner@example.com")
    teammate = account(app, "Участник", "member@example.com")
    create_project(owner)
    assert "не зарегистрирован" in submit(
        owner, "/projects/1/members", email="missing@example.com"
    ).get_data(as_text=True)
    assert "Участник" in submit(owner, "/projects/1/members", email="member@example.com").get_data(
        as_text=True
    )
    assert "уже состоит" in submit(
        owner, "/projects/1/members", email="member@example.com"
    ).get_data(as_text=True)
    assert teammate.get("/projects/1/tasks").status_code == 200
    assert submit(teammate, "/projects/1/edit", name="Hack").status_code == 403
    assert submit(owner, "/projects/1/members/1", action="remove").status_code == 403
    assert "Администратор" in submit(owner, "/projects/1/members/2", action="admin").get_data(
        as_text=True
    )
    assert submit(teammate, "/projects/1/members", email="unknown@example.com").status_code == 200
    submit(owner, "/projects/1/members/2", action="remove")
    assert teammate.get("/projects/1/tasks").status_code == 404


def test_tasks_assignment_deadline_progress_and_notifications(app):
    owner = account(app, "Владелец", "owner@example.com")
    teammate = account(app, "Участник", "member@example.com")
    account(app, "Посторонний", "out@example.com")
    create_project(owner)
    submit(owner, "/projects/1/members", email="member@example.com")
    assert "должен быть участником" in submit(
        owner, "/projects/1/tasks", title="Нельзя", priority="2", assignee_id="3"
    ).get_data(as_text=True)
    assert "Название задачи" in submit(
        owner, "/projects/1/tasks", title=" ", priority="1"
    ).get_data(as_text=True)
    response = submit(
        owner,
        "/projects/1/tasks",
        title="Сделать отчёт",
        priority="5",
        assignee_id="2",
        due_date="2027-01-15",
    )
    assert "Сделать отчёт" in response.get_data(as_text=True)
    assert "2027-01-15" in response.get_data(as_text=True)
    # The assignee may update status but cannot arbitrarily change assignment.
    submit(teammate, "/projects/1/tasks/1", status="doing", assignee_id="1")
    submit(teammate, "/projects/1/tasks/1", status="done")
    html = owner.get("/projects/1/tasks").get_data(as_text=True)
    assert re.search(r"<strong>1</strong><br>Готово", html)
    assert "Исполнитель: Участник" in html
    assert "Вам назначена задача: Сделать отчёт" in teammate.get("/profile").get_data(as_text=True)
    assert "Новое" not in submit(teammate, "/profile/read").get_data(as_text=True)
    submit(owner, "/projects/1/members/2", action="remove")
    assert "Исполнитель: Не назначен" in owner.get("/projects/1/tasks").get_data(as_text=True)


def test_data_survives_application_restart(app):
    owner = account(app, "Владелец", "owner@example.com")
    create_project(owner)
    submit(owner, "/projects/1/tasks", title="Проверка сохранения", priority="3")
    restarted = create_app(dict(app.config))
    client = restarted.test_client()
    login(client, "owner@example.com")
    assert "Проверка сохранения" in client.get("/projects/1/tasks").get_data(as_text=True)
    assert client.get("/health").json == {"status": "ok"}


def test_csrf_required(app):
    client = app.test_client()
    assert client.post("/register", data={"username": "x"}).status_code == 400
    assert client.post("/login", data={"csrf_token": "fake"}).status_code == 400
