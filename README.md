# CampusConnect - Placement Portal Application

A robust, monolithic web application built to streamline campus recruitment activities. This portal connects the Institute Administration, hiring Companies, and Students into a single, cohesive ecosystem.

## 🚀 Key Features

* **Role-Based Access Control (RBAC):** Secure, isolated dashboards for Admins, Companies, and Students using server-side session management.
* **Institute Admin Oversight:** Full control to verify/reject company registrations, approve placement drives, and deactivate/blacklist user accounts.
* **Company Management:** Verified companies can post job drives, set eligibility criteria, and update student application statuses (Shortlisted, Selected, Rejected).
* **Student Gateway:** Students can browse approved job postings, apply with a single click (with duplicate application prevention), and track their real-time selection status.
* **Modern UI/UX:** Fully responsive, mobile-first design built with standard Bootstrap 5, featuring a native light/dark mode toggle and custom CSS variables.

## 🛠️ Tech Stack

* **Backend:** Python 3, Flask
* **Database:** SQLite, Flask-SQLAlchemy (ORM)
* **Authentication:** Flask-Login, Werkzeug (Password Hashing)
* **Frontend:** HTML5, CSS3, Jinja2, Bootstrap 5, Bootstrap Icons

## ⚙️ Local Installation & Setup

This project uses `uv` for lightning-fast Python package and environment management.

1. **Clone or Extract the Repository:**
   Navigate into the project directory in your terminal.

2. **Create a Virtual Environment:**
   ```bash
   uv venv