# Project Management CLI Tool

This is my summative lab for Module 4 at Moringa. It's a small command-line app for keeping track of users, their projects and the tasks inside those projects. Everything runs in the terminal and gets saved to a JSON file (`data/data.json`), so your data is still there the next time you run it.

I built it to practise OOP in Python: classes, inheritance, properties, and linking objects to each other.

## What it can do

- Add users (name and an optional email) and list them
- Give a user one or more projects, each with a description and a due date
- Search projects by keyword, or only show one person's projects
- Edit a project's title, description or due date later on
- Add tasks to a project and assign people to them (a task can have more than one person)
- Mark tasks as done, and see how many tasks in each project are finished

How the data connects:
- A user can own many projects, and a project can have many tasks (one-to-many).
- A task can have several contributors, and one person can be on tasks across different projects (many-to-many).

I used two packages from PyPI:
- `rich`, for the coloured tables in the terminal
- `python-dateutil`, so you can type dates like "31 Dec 2026" or "2026-12-31" and both work

## How the code is organised

```
project-cli/
├── main.py          # where the commands are set up (argparse)
├── models/          # Person, User, Project and Task classes
├── utils/
│   ├── storage.py   # saving to / loading from the JSON file
│   ├── display.py   # the rich tables
│   └── helpers.py   # date parsing and small helpers
├── data/data.json   # saved data (has a bit of sample data in it)
├── tests/           # pytest tests
├── Pipfile
└── requirements.txt
```

`User` inherits from a `Person` class, which handles checking the name and email. Each model keeps track of its own objects and IDs using class attributes.

## Getting started

You need Python 3.10 or newer.

```bash
git clone https://github.com/steveowaka/project-cli.git
cd project-cli
```

Then install the packages. I used a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If you prefer pipenv, run `pipenv install --dev` and then `pipenv shell` instead.

## Using it

To see all the commands:

```bash
python main.py --help
```

You can also get help for a single command, e.g. `python main.py add-task --help`.

Here's a quick run-through from scratch:

```bash

python main.py add-user --name "Alex" --email alex@example.com
python main.py add-user --name "Sam"


python main.py add-project --user "Alex" --title "CLI Tool" --description "Project manager" --due-date 2026-12-31


python main.py add-task --project "CLI Tool" --title "Implement add-task" --assign "Alex, Sam"
python main.py add-task --project "CLI Tool" --title "Write README" --assign "Sam"


python main.py complete-task --id 1


python main.py list-projects --user "Alex"
python main.py list-tasks --user "Sam"
```

The other commands:

- `list-users` shows everyone
- `search-projects --keyword cli` finds projects with that word in the title or description
- `update-project --project "CLI Tool" --due-date "15 Jan 2027"` changes a project's details. You can use the project's title or its ID.
- `assign-task --id 2 --user "Alex"` adds someone to an existing task
- `list-tasks --project "CLI Tool"` shows the tasks in one project

If something isn't working, put `--debug` before the command (e.g. `python main.py --debug list-users`) to see the log messages.

## Tests

```bash
pytest
```

The tests cover the classes, the relationships, and the CLI commands. They also check what happens with a missing or broken data file. They use a temporary file, so they won't mess with your real `data.json`.

## Known issues / things I'd add next

- Names have to be unique, because commands look users and projects up by name. Two people called "Alex" would clash.
- You can't delete users, projects or tasks yet.
- Everything is stored in one JSON file. That's fine for a small team, but it wouldn't work well with lots of people using it at once.
