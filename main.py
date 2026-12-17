"""TASK//FLOW: a small personal task manager built with Flask."""
import os
import secrets
from datetime import datetime, timezone

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import SQLAlchemyError
from wtforms import DateField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

app = Flask(__name__, instance_relative_config=True)
os.makedirs(app.instance_path, exist_ok=True)

# Set SECRET_KEY in the environment for real use. The random fallback
# changes on every restart, which only expires forms that are already open.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///" + os.path.join(app.instance_path, "tasks.db")
)

db = SQLAlchemy(app)
CSRFProtect(app)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    due_date = db.Column(db.Date)
    priority = db.Column(db.String(10), nullable=False, default="Medium")
    is_completed = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class TaskForm(FlaskForm):
    title = StringField(
        "Title",
        filters=[lambda value: value.strip() if value else value],
        validators=[DataRequired(), Length(max=150)],
    )
    description = TextAreaField("Description", validators=[Optional()])
    due_date = DateField("Due date", validators=[Optional()])
    priority = SelectField("Priority", choices=["Low", "Medium", "High"], default="Medium")
    submit = SubmitField("Save task")


class ActionForm(FlaskForm):
    """Empty form that supplies the CSRF token for Complete and Delete."""


def save_changes(success_message):
    """Commit the session, rolling back if the database reports an error."""
    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error")
        flash("The change was not saved. Please try again.", "error")
        return False
    flash(success_message, "success")
    return True


@app.route("/")
def index():
    status = request.args.get("status", "all")
    if status not in ("all", "pending", "completed"):
        status = "all"

    query = Task.query
    if status != "all":
        query = query.filter(Task.is_completed.is_(status == "completed"))

    # Pending first, then earliest due date (undated last), then newest.
    tasks = query.order_by(
        Task.is_completed,
        Task.due_date.is_(None),
        Task.due_date,
        Task.created_at.desc(),
    ).all()

    total = Task.query.count()
    completed = Task.query.filter(Task.is_completed.is_(True)).count()
    return render_template(
        "index.html", tasks=tasks, status=status, total=total,
        completed=completed, pending=total - completed, action_form=ActionForm(),
    )


@app.route("/add", methods=["GET", "POST"])
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task()
        form.populate_obj(task)  # copies the fields that match model columns
        db.session.add(task)
        if save_changes("Task added."):
            return redirect(url_for("index"))
    return render_template("add_task.html", form=form)


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    task = db.get_or_404(Task, task_id)
    form = TaskForm(obj=task)  # prefills the form on GET
    if form.validate_on_submit():
        form.populate_obj(task)
        if save_changes("Task updated."):
            return redirect(url_for("index"))
    return render_template("edit_task.html", form=form, task=task)


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    task = db.get_or_404(Task, task_id)
    if not ActionForm().validate_on_submit():
        abort(400)
    task.is_completed = not task.is_completed
    save_changes("Task completed." if task.is_completed else "Task moved to pending.")
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    if not ActionForm().validate_on_submit():
        abort(400)
    db.session.delete(task)
    save_changes("Task deleted.")
    return redirect(url_for("index"))


# Create any missing tables at startup.
with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run()
