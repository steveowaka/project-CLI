"""Pretty terminal output using the 'rich' package."""

from rich.console import Console
from rich.table import Table

console = Console()


def success(message):
    console.print(f"[bold green]✔[/] {message}")


def error(message):
    console.print(f"[bold red]Error:[/] {message}")


def show_users(users):
    if not users:
        console.print("[yellow]No users yet. Add one with add-user.[/]")
        return
    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name", style="cyan")
    table.add_column("Email")
    table.add_column("Projects", justify="right")
    for user in users:
        table.add_row(str(user.id), user.name, user.email or "-", str(len(user.projects())))
    console.print(table)


def show_projects(projects, title="Projects"):
    if not projects:
        console.print("[yellow]No projects found.[/]")
        return
    table = Table(title=title)
    table.add_column("ID", justify="right")
    table.add_column("Title", style="cyan")
    table.add_column("Owner")
    table.add_column("Due")
    table.add_column("Tasks done", justify="right")
    table.add_column("Description")
    for project in projects:
        owner = project.owner()
        done, total = project.progress()
        table.add_row(
            str(project.id),
            project.title,
            owner.name if owner else "?",
            project.due_date or "-",
            f"{done}/{total}",
            project.description or "-",
        )
    console.print(table)


def show_tasks(tasks, title="Tasks"):
    if not tasks:
        console.print("[yellow]No tasks found.[/]")
        return
    table = Table(title=title)
    table.add_column("ID", justify="right")
    table.add_column("Task", style="cyan")
    table.add_column("Project")
    table.add_column("Status")
    table.add_column("Assigned to")
    for task in tasks:
        project = task.project()
        status = "[green]complete[/]" if task.is_complete else "[yellow]pending[/]"
        names = ", ".join(u.name for u in task.contributors()) or "-"
        table.add_row(str(task.id), task.title, project.title if project else "?", status, names)
    console.print(table)
