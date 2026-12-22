"""Web application for managing student projects."""

import os
import secrets
import sqlite3
from datetime import date
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from app.services.project_service import ProjectService
from app.services.task_service import TaskService
from app.storage import close_db, db, init_db

STATUSES = {"todo": "К выполнению", "doing": "В работе", "done": "Готово"}
ROLES = {"owner": "Владелец", "admin": "Администратор", "member": "Участник"}


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    data_dir = Path(os.environ.get("DATA_DIR", app.instance_path))
    app.config.from_mapping(
        DATABASE=str(data_dir / "projects.sqlite3"),
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    if config:
        app.config.update(config)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    if not app.config["SECRET_KEY"]:
        key_file = Path(app.config["DATABASE"]).parent / ".secret-key"
        try:
            with key_file.open("x", encoding="utf-8") as file:
                file.write(secrets.token_hex(32))
            key_file.chmod(0o600)
        except FileExistsError:
            pass
        app.config["SECRET_KEY"] = key_file.read_text(encoding="utf-8")
    app.teardown_appcontext(close_db)

    @app.before_request
    def load_user():
        if request.method == "POST":
            expected = session.get("csrf_token", "")
            if not expected or not secrets.compare_digest(
                expected, request.form.get("csrf_token", "")
            ):
                abort(400, "Недействительный токен формы")
        user_id = session.get("user_id")
        g.user = (
            db().execute("SELECT id, username, email FROM users WHERE id=?", (user_id,)).fetchone()
        )
        if (
            request.endpoint not in {"index", "login", "register", "static", "health"}
            and not g.user
        ):
            return redirect(url_for("login"))
        return None

    @app.context_processor
    def template_context():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return dict(csrf_token=session["csrf_token"], statuses=STATUSES, roles=ROLES)

    def project_access(project_id, manager=False, owner=False):
        project = (
            db()
            .execute(
                "SELECT p.*, m.role FROM projects p JOIN members m ON m.project_id=p.id "
                "WHERE p.id=? AND m.user_id=?",
                (project_id, g.user["id"]),
            )
            .fetchone()
        )
        if project is None:
            abort(404)
        if (owner and project["role"] != "owner") or (
            manager and project["role"] not in {"owner", "admin"}
        ):
            abort(403)
        return project

    def notify_assignee(task_id, assignee_id, title):
        if assignee_id:
            db().execute(
                "INSERT INTO notifications(user_id,task_id,message) VALUES (?,?,?)",
                (assignee_id, task_id, f"Вам назначена задача: {title}"),
            )

    def member_id(project_id, raw_id):
        if not raw_id:
            return None
        try:
            user_id = int(raw_id)
        except ValueError as exc:
            raise ValueError("Некорректный исполнитель") from exc
        if (
            not db()
            .execute(
                "SELECT 1 FROM members WHERE project_id=? AND user_id=?", (project_id, user_id)
            )
            .fetchone()
        ):
            raise ValueError("Исполнитель должен быть участником команды")
        return user_id

    def parse_due(raw_date):
        if not raw_date:
            return None
        try:
            return date.fromisoformat(raw_date).isoformat()
        except ValueError as exc:
            raise ValueError("Укажите корректный срок") from exc

    @app.get("/")
    def index():
        return redirect(url_for("projects" if g.user else "login"))

    @app.get("/health")
    def health():
        db().execute("SELECT 1")
        return {"status": "ok"}

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if not name or len(name) > 100 or not email or "@" not in email or len(email) > 254:
                flash("Введите имя и корректную электронную почту.")
            elif not 8 <= len(password) <= 128:
                flash("Пароль должен содержать от 8 до 128 символов.")
            else:
                try:
                    with db():
                        db().execute(
                            "INSERT INTO users(username,email,password_hash) VALUES (?,?,?)",
                            (name, email, generate_password_hash(password)),
                        )
                    flash("Учётная запись создана. Войдите в систему.")
                    return redirect(url_for("login"))
                except sqlite3.IntegrityError:
                    flash("Такая электронная почта уже зарегистрирована.")
        return render_template("login.html", registration=True)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = db().execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
            if (
                user
                and len(password) <= 128
                and check_password_hash(user["password_hash"], password)
            ):
                session.clear()
                session["user_id"] = user["id"]
                return redirect(url_for("projects"))
            flash("Неверная электронная почта или пароль.")
        return render_template("login.html", registration=False)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/profile")
    def profile():
        notifications = (
            db()
            .execute(
                "SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC", (g.user["id"],)
            )
            .fetchall()
        )
        return render_template("profile.html", notifications=notifications)

    @app.post("/profile/read")
    def read_notifications():
        with db():
            db().execute("UPDATE notifications SET seen=1 WHERE user_id=?", (g.user["id"],))
        return redirect(url_for("profile"))

    @app.route("/projects", methods=["GET", "POST"])
    def projects():
        if request.method == "POST":
            try:
                model = ProjectService().create_project(
                    request.form.get("name", ""),
                    request.form.get("description", "").strip(),
                    g.user["id"],
                )
                if len(model.name) > 150 or len(model.description) > 2000:
                    raise ValueError("Слишком длинное название или описание")
                with db():
                    cursor = db().execute(
                        "INSERT INTO projects(name,description,owner_id) VALUES (?,?,?)",
                        (model.name, model.description, model.owner_id),
                    )
                    db().execute(
                        "INSERT INTO members(project_id,user_id,role) VALUES (?,?, 'owner')",
                        (cursor.lastrowid, g.user["id"]),
                    )
                return redirect(url_for("tasks", project_id=cursor.lastrowid))
            except ValueError as exc:
                flash(str(exc))
        rows = (
            db()
            .execute(
                "SELECT p.*, m.role, (SELECT count(*) FROM members "
                "WHERE project_id=p.id) AS member_count "
                "FROM projects p JOIN members m ON m.project_id=p.id "
                "WHERE m.user_id=? ORDER BY p.id DESC",
                (g.user["id"],),
            )
            .fetchall()
        )
        return render_template("projects.html", projects=rows)

    @app.get("/tasks")
    def task_redirect():
        return redirect(url_for("projects"))

    @app.route("/projects/<int:project_id>/tasks", methods=["GET", "POST"])
    def tasks(project_id):
        project = project_access(project_id)
        if request.method == "POST":
            try:
                model = TaskService().create_task(
                    request.form.get("title", ""), project_id, int(request.form.get("priority", 1))
                )
                if len(model.title) > 200:
                    raise ValueError("Название задачи слишком длинное")
                assignee = member_id(project_id, request.form.get("assignee_id"))
                due = parse_due(request.form.get("due_date"))
                with db():
                    cursor = db().execute(
                        "INSERT INTO tasks(project_id,title,creator_id,assignee_id,"
                        "priority,due_date) "
                        "VALUES (?,?,?,?,?,?)",
                        (project_id, model.title, g.user["id"], assignee, model.priority, due),
                    )
                    notify_assignee(cursor.lastrowid, assignee, model.title)
                return redirect(url_for("tasks", project_id=project_id))
            except ValueError as exc:
                flash(str(exc))
        members = (
            db()
            .execute(
                "SELECT u.id, u.username, u.email, m.role FROM users u "
                "JOIN members m ON m.user_id=u.id WHERE m.project_id=? ORDER BY u.username",
                (project_id,),
            )
            .fetchall()
        )
        task_list = (
            db()
            .execute(
                "SELECT t.*, u.username AS assignee FROM tasks t LEFT JOIN users u "
                "ON u.id=t.assignee_id WHERE t.project_id=? ORDER BY t.priority DESC, t.id",
                (project_id,),
            )
            .fetchall()
        )
        counts = {status: sum(t["status"] == status for t in task_list) for status in STATUSES}
        return render_template(
            "tasks.html", project=project, members=members, tasks=task_list, counts=counts
        )

    @app.post("/projects/<int:project_id>/edit")
    def edit_project(project_id):
        project_access(project_id, owner=True)
        try:
            model = ProjectService().create_project(
                request.form.get("name", ""),
                request.form.get("description", "").strip(),
                g.user["id"],
            )
            if len(model.name) > 150 or len(model.description) > 2000:
                raise ValueError("Слишком длинное название или описание")
            with db():
                db().execute(
                    "UPDATE projects SET name=?,description=? WHERE id=?",
                    (model.name, model.description, project_id),
                )
        except ValueError as exc:
            flash(str(exc))
        return redirect(url_for("tasks", project_id=project_id))

    @app.post("/projects/<int:project_id>/members")
    def add_member(project_id):
        project_access(project_id, manager=True)
        email = request.form.get("email", "").strip().lower()
        user = db().execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
        if user is None:
            flash("Пользователь не зарегистрирован.")
        else:
            try:
                with db():
                    db().execute(
                        "INSERT INTO members(project_id,user_id,role) VALUES (?,?,'member')",
                        (project_id, user["id"]),
                    )
            except sqlite3.IntegrityError:
                flash("Пользователь уже состоит в команде.")
        return redirect(url_for("tasks", project_id=project_id))

    @app.post("/projects/<int:project_id>/members/<int:user_id>")
    def manage_member(project_id, user_id):
        project_access(project_id, owner=True)
        member = (
            db()
            .execute(
                "SELECT role FROM members WHERE project_id=? AND user_id=?", (project_id, user_id)
            )
            .fetchone()
        )
        if member is None:
            abort(404)
        if member["role"] == "owner":
            abort(403)
        action = request.form.get("action")
        with db():
            if action == "remove":
                db().execute(
                    "UPDATE tasks SET assignee_id=NULL WHERE project_id=? AND assignee_id=?",
                    (project_id, user_id),
                )
                db().execute(
                    "DELETE FROM members WHERE project_id=? AND user_id=?", (project_id, user_id)
                )
            elif action in {"admin", "member"}:
                db().execute(
                    "UPDATE members SET role=? WHERE project_id=? AND user_id=?",
                    (action, project_id, user_id),
                )
            else:
                abort(400)
        return redirect(url_for("tasks", project_id=project_id))

    @app.post("/projects/<int:project_id>/tasks/<int:task_id>")
    def update_task(project_id, task_id):
        project = project_access(project_id)
        task = (
            db()
            .execute("SELECT * FROM tasks WHERE id=? AND project_id=?", (task_id, project_id))
            .fetchone()
        )
        if task is None:
            abort(404)
        can_manage = project["role"] in {"owner", "admin"} or task["creator_id"] == g.user["id"]
        if not can_manage and task["assignee_id"] != g.user["id"]:
            abort(403)
        try:
            status = request.form.get("status", task["status"])
            if status not in STATUSES:
                raise ValueError("Некорректный статус")
            assignee = task["assignee_id"]
            due = task["due_date"]
            if can_manage:
                assignee = member_id(
                    project_id, request.form.get("assignee_id", str(assignee or ""))
                )
                due = parse_due(request.form.get("due_date", due))
            with db():
                db().execute(
                    "UPDATE tasks SET status=?,assignee_id=?,due_date=? WHERE id=?",
                    (status, assignee, due, task_id),
                )
                if assignee != task["assignee_id"]:
                    notify_assignee(task_id, assignee, task["title"])
        except ValueError as exc:
            flash(str(exc))
        return redirect(url_for("tasks", project_id=project_id))

    with app.app_context():
        init_db()
    return app


if __name__ == "__main__":
    create_app().run()
