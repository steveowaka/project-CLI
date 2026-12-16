"""CLI entry point for the Project Management tool.

Examples:
    python main.py add-user --name "Alex" --email alex@example.com
    python main.py add-project --user "Alex" --title "CLI Tool" --due-date 2026-12-31
    python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "Alex"
    python main.py complete-task --id 1
"""

import argparse
import logging
import sys

from models import User, Project, Task
from utils import display
from utils.helpers import split_names
from utils.storage import load_data, save_data


def add_user(args):
    user = User.create(args.name, args.email)
    display.success(f"Added user {user}")
    return True


def list_users(args):
    display.show_users(User.all())
    return False


def add_project(args):
    owner = require_user(args.user)
    project = Project.create(args.title, owner, args.description, args.due_date)
    display.success(f"Added project '{project.title}' for {owner.name}")
    return True


def list_projects(args):
    if args.user:
        user = require_user(args.user)
        display.show_projects(user.projects(), title=f"{user.name}'s projects")
    else:
        display.show_projects(Project.all())
    return False


def search_projects(args):
    results = Project.search(args.keyword)
    if args.user:
        user = require_user(args.user)
        results = [p for p in results if p.owner_id == user.id]
    display.show_projects(results, title=f"Projects matching '{args.keyword}'")
    return False


def update_project(args):
    project = require_project(args.project)
    if args.title is None and args.description is None and args.due_date is None:
        raise ValueError("Give at least one of --title, --description or --due-date.")
    if args.title is not None:
        project.title = args.title
    if args.description is not None:
        project.description = args.description
    if args.due_date is not None:
        project.due_date = args.due_date
    display.success(f"Updated project '{project.title}'")
    return True


def add_task(args):
    project = require_project(args.project)
    contributors = [require_user(name) for name in split_names(args.assign)]
    task = Task.create(args.title, project, contributors)
    display.success(f"Added task '{task.title}' (ID {task.id}) to '{project.title}'")
    return True


def assign_task(args):
    task = require_task(args.id)
    user = require_user(args.user)
    task.assign(user)
    display.success(f"Assigned {user.name} to task '{task.title}'")
    return True


def list_tasks(args):
    if args.project:
        project = require_project(args.project)
        display.show_tasks(project.tasks(), title=f"Tasks in '{project.title}'")
    elif args.user:
        user = require_user(args.user)
        display.show_tasks(user.tasks(), title=f"Tasks for {user.name}")
    else:
        display.show_tasks(Task.all())
    return False


def complete_task(args):
    task = require_task(args.id)
    if task.is_complete:
        display.success(f"Task '{task.title}' was already complete")
        return False
    task.mark_complete()
    display.success(f"Marked task '{task.title}' as complete")
    return True


# ---------- lookups that give friendly errors ----------

def require_user(name):
    user = User.find_by_name(name)
    if user is None:
        raise ValueError(f"No user named '{name}'. See list-users.")
    return user


def require_project(key):
    """Find a project by ID number or by title."""
    project = Project.find_by_id(int(key)) if str(key).isdigit() else Project.find_by_title(key)
    if project is None:
        raise ValueError(f"No project '{key}'. See list-projects.")
    return project


def require_task(task_id):
    task = Task.find_by_id(task_id)
    if task is None:
        raise ValueError(f"No task with ID {task_id}. See list-tasks.")
    return task


# ---------- argparse setup ----------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Manage users, projects and tasks from the command line.",
    )
    parser.add_argument("--debug", action="store_true", help="show debug logs")
    sub = parser.add_subparsers(dest="command", metavar="COMMAND")

    p = sub.add_parser("add-user", help="create a user")
    p.add_argument("--name", required=True, help="user's name")
    p.add_argument("--email", default="", help="user's email")
    p.set_defaults(func=add_user)

    p = sub.add_parser("list-users", help="show all users")
    p.set_defaults(func=list_users)

    p = sub.add_parser("add-project", help="create a project for a user")
    p.add_argument("--user", required=True, help="owner's name")
    p.add_argument("--title", required=True, help="project title")
    p.add_argument("--description", default="", help="short description")
    p.add_argument("--due-date", help="due date, e.g. 2026-12-31")
    p.set_defaults(func=add_project)

    p = sub.add_parser("list-projects", help="show projects (optionally for one user)")
    p.add_argument("--user", help="only show this user's projects")
    p.set_defaults(func=list_projects)

    p = sub.add_parser("search-projects", help="search projects by keyword")
    p.add_argument("--keyword", required=True, help="text to look for")
    p.add_argument("--user", help="only search this user's projects")
    p.set_defaults(func=search_projects)

    p = sub.add_parser("update-project", help="edit a project's details")
    p.add_argument("--project", required=True, help="project ID or title")
    p.add_argument("--title", help="new title")
    p.add_argument("--description", help="new description")
    p.add_argument("--due-date", help="new due date")
    p.set_defaults(func=update_project)

    p = sub.add_parser("add-task", help="add a task to a project")
    p.add_argument("--project", required=True, help="project ID or title")
    p.add_argument("--title", required=True, help="task title")
    p.add_argument("--assign", help="contributor names, comma separated")
    p.set_defaults(func=add_task)

    p = sub.add_parser("assign-task", help="add a contributor to a task")
    p.add_argument("--id", type=int, required=True, help="task ID")
    p.add_argument("--user", required=True, help="user's name")
    p.set_defaults(func=assign_task)

    p = sub.add_parser("list-tasks", help="show tasks (by project or user)")
    p.add_argument("--project", help="project ID or title")
    p.add_argument("--user", help="user's name")
    p.set_defaults(func=list_tasks)

    p = sub.add_parser("complete-task", help="mark a task as complete")
    p.add_argument("--id", type=int, required=True, help="task ID")
    p.set_defaults(func=complete_task)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )

    if not args.command:
        parser.print_help()
        return 0

    load_data()
    try:
        changed = args.func(args)
    except ValueError as err:
        display.error(str(err))
        return 1

    if changed:
        save_data()
    return 0


if __name__ == "__main__":
    sys.exit(main())
