# 📚 Library Management System

A web-based Library Management System developed using **Python, Django, and SQLite** to manage library operations digitally.

## 🚀 Project Overview

The Library Management System helps manage books, students, book records, transactions, fines, and reports through a web-based application.

## 🛠️ Technologies Used

- **Backend:** Python, Django
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite
- **API:** Django REST Framework

## ✨ Project Modules

- **Books Management:** Manage book records.
- **Student Management:** Manage student information.
- **Dashboard:** Access library information.
- **Fine Management:** Manage fine-related records.
- **Reports:** View library reports.
- **Settings:** Manage application settings.
- **Issue Management:** Manage book issue records.

## 📂 Project Structure

```text
Library-Management-System/
│
├── books/
├── dashboard/
├── fine/
├── issue/
├── library/
├── reports/
├── settings_app/
├── students/
├── static/
├── manage.py
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

1. Clone the repository:

```bash
git clone https://github.com/praptishah0606-byte/Library-Management-System.git
```

2. Open the project folder:

```bash
cd Library-Management-System
```

3. Create a virtual environment:

```bash
python -m venv venv
```

4. Activate the environment on Windows:

```bash
venv\Scripts\activate
```

5. Install the required dependencies:

```bash
pip install django djangorestframework qrcode[pil]
```

6. Apply database migrations:

```bash
python manage.py migrate
```

7. Start the development server:

```bash
python manage.py runserver
```

8. Open in your browser:

```text
http://127.0.0.1:8000/
```

## 👩‍💻 Developer

**Prapti Shah**

IMScIT Student | Aspiring Software Developer

GitHub: [@praptishah0606-byte](https://github.com/praptishah0606-byte)

---

⭐ If you find this project useful, feel free to explore the repository!
