# Role-Based Access

A simple Django project for managing roles, permissions, modules, and user access.

![Project preview](src/preview.png)

## What it does

- Create and edit roles
- Assign roles to users
- Organize permissions by module
- View a small access dashboard
- Handle users without roles gracefully

## Stack

- Python
- Django
- SQLite
- Bootstrap

## Quick start

1. Create a virtual environment
2. Install the dependencies
3. Run migrations
4. Create a superuser
5. Load the initial RBAC data
6. Start the server

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_initial_data
python manage.py runserver
```

## Main areas

- `Dashboard`: overview of roles, modules, permissions, and users
- `Roles`: create access profiles
- `Users`: assign or remove roles
- `Modules`: group permissions by area
- `Permissions`: define what each role can do
 