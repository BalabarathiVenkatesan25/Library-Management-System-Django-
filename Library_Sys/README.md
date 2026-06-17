# Library Management System

A Django-based Library Management System with role-based access control, reservation handling, borrowing management, notifications, Celery background tasks, and admin reports.

---

# Tech Stack

- Python
- Django
- SQLite
- Celery
- Celery Beat
- Poetry
- Bootstrap
- jQuery
- Ajax
- DataTables

---

# Project Structure

```text
Library_Sys/
│
├── config/           # Django Project Configuration
├── accounts/         # Authentication & Authorization
├── books/            # Book Catalog Management
├── reservations/     # Reservation System
├── borrowings/       # Borrow & Return Management
├── notifications/    # Email Notifications & Reminders
├── reports/          # Admin Reports
```

---

# Steps to Run the Application

## 1. Navigate to Project Folder

```bash
cd Library_Sys
```

---

## 2. Install Dependencies

```bash
poetry install
```

---

## 3. Apply Migrations

```bash
poetry run python manage.py makemigrations
poetry run python manage.py migrate
```

---

## 4. Create Superuser

```bash
poetry run python manage.py createsuperuser
```

---

## 5. Create Groups and Permissions

```bash
poetry run python manage.py create_groups
```

This command automatically creates:
- Admin group
- Librarian group
- Member group
- Required permissions

---

## 6. Start Django Development Server

```bash
poetry run python manage.py runserver
```

---

## 7. Start Celery Worker

```bash
poetry run celery -A config worker --pool=solo -l info
```

---

## 8. Start Celery Beat

```bash
poetry run celery -A config beat -l info
```

---

# Features

# Module 1 — Authentication & Authorization

## Roles

- Admin
- Librarian
- Member

## Features

- User Registration
- User Login & Logout
- Role-based Access Control
- Group-based Permissions
- Email-based Authentication

## Notes

- Users can select roles during registration.
- Librarians must register using a professional email.

Example:

```text
librarian@library.com
```

---

# Module 2 — Book Catalog Management

## Admin & Librarian

- Add Books
- Edit Books
- Delete Books
- Manage Inventory

## Member

- View Book List
- Search Books
- Check Availability

---

# Module 3 — Reservation System

## Features

- Members can reserve books.
- Reservation is valid for 24 hours.
- Duplicate reservation for the same book is restricted.
- Members can cancel reservations.
- Librarians can manage reservations.

## Reservation Status

- Active
- Completed
- Cancelled
- Expired

## Notes

Expired reservations are currently handled using custom commands and scheduled Celery tasks.

---

# Module 4 — Borrow & Return System

## Librarian Features

- Convert reservation into borrowing
- Set due dates
- Mark books as returned
- Manage overdue books

## Member Features

- View borrowed books
- View borrowing history

## Notes

Books not returned before the due date are automatically marked as overdue.

---

# Module 5 — Notifications & Background Tasks

Notifications are sent for:

- Reservation confirmation
- Reservation expiration
- Borrowing confirmation
- Due date reminders
- Overdue notifications

## Background Processing

Implemented using:
- Celery
- Celery Beat

---

# Module 6 — Dashboards

## Member Dashboard

- View reservations
- View borrowed books
- Check due dates

## Librarian Dashboard

- Manage books
- Manage reservations
- Manage borrowings

---

# Module 7 — Admin Reports

Admin can view:

- Summary Report
- Reservations Per Day
- Borrowings Per Day
- Book Utilization Report
- Overdue Summary

---