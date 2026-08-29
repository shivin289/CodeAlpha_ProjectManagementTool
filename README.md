# Basecamp Board — Real-Time Project Management Tool

A Trello/Asana-style collaborative project management tool built for the **CodeAlpha Full Stack Development Internship — Task 3**, including the bonus real-time updates feature.

## Features

- **Auth system** — registration, login, logout (Django's built-in auth)
- **Project boards** — create projects, invite members by username, role-based access (owner/member)
- **Kanban board** — default To Do / In Progress / Done columns, drag-and-drop tasks between columns
- **Task cards** — title, description, priority (low/medium/high), assignee, due date
- **Task detail & comments** — dedicated page per task with a comment thread for team discussion
- **Real-time updates (bonus)** — built with **Django Channels** + WebSockets: when any team member creates, moves, deletes a task, adds a comment, or joins a project, everyone else viewing that board sees a live notification banner and the board auto-refreshes
- **Custom, distinctive UI** — dark, focused "productivity tool" aesthetic (deliberately different from a generic Bootstrap admin theme)

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Django 6 + Django Channels (ASGI) |
| Real-time | WebSockets via Channels, in-memory channel layer |
| Frontend | Django Templates, vanilla CSS/JS (native HTML5 drag-and-drop API) |
| Database | SQLite (dev) |
| Auth | Django's built-in `django.contrib.auth` |
| ASGI server | Daphne |

## Project Structure

```
CodeAlpha_ProjectManagementTool/
├── pmtool/                # Settings, ASGI app, root URLs
├── projects/               # Core app
│   ├── models.py          # Project, Membership, Column, Task, Comment
│   ├── views.py            # Dashboard, board, task CRUD, comments, member invite
│   ├── consumers.py         # WebSocket consumer (BoardConsumer)
│   ├── routing.py           # WebSocket URL routes
│   └── admin.py
├── accounts/                # Registration app
├── templates/                # HTML templates (base, projects/, accounts/)
├── static/css/style.css      # Custom stylesheet
├── static/js/board.js         # Drag-and-drop + WebSocket client logic
└── manage.py
```

## Setup & Run Locally

Because this app uses WebSockets, it must run on an **ASGI server** (not the default `runserver` alone in older Django setups — though modern `runserver` does support ASGI dev mode; **Daphne** is used here for reliability).

```bash
# 1. Create a virtual environment
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Create an admin user
python manage.py createsuperuser

# 5. Run the ASGI server
daphne -b 0.0.0.0 -p 8000 pmtool.asgi:application
# (Alternatively, Django's `runserver` also works for HTTP+WS in dev.)
```

Visit `http://127.0.0.1:8000/` to sign up and create your first project board.

## How Real-Time Works

1. Each project board opens a WebSocket connection to `/ws/board/<project_id>/`, scoped to that project via a Channels "group."
2. When any team member performs an action (create/move/delete task, add comment, add member), the Django view calls `channel_layer.group_send(...)` after saving to the database.
3. `BoardConsumer` pushes that event to every connected browser in the group.
4. Client-side JS (`board.js`) shows a live notification banner and refreshes the board so all members stay in sync — no manual page reload needed.

## Notes for Submission

- Push this folder to a GitHub repo named `CodeAlpha_ProjectManagementTool` (per task instructions).
- To test multi-user real-time updates: open the same project board in two browser windows (two different logged-in users who are both members), and create/move a task in one — watch it update live in the other.
- Record your video walkthrough covering: creating a project → adding members → creating/moving tasks on the board → commenting on a task → demonstrating the live update between two browser sessions.
