# Hospital Management System

A Django-based Hospital Management System that allows patients to book appointments with doctors and manage their medical records.

## Features

- User authentication (Admin and Patient)
- Department management
- Doctor profiles and listings
- Appointment booking system
- Patient medical history
- Responsive design using Bootstrap

## Setup Instructions

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
- Windows:
```bash
.\venv\Scripts\activate
```
- Linux/Mac:
```bash
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser:
```bash
python manage.py createsuperuser
```

6. Run the development server:
```bash
python manage.py runserver
```

7. Access the application:
- Main site: http://localhost:8000/
- Admin interface: http://localhost:8000/admin/

## Usage

1. Login to the admin interface using the superuser credentials
2. Create departments and add doctors
3. Register patients through the admin interface
4. Patients can book appointments through the main interface
5. Doctors can manage appointments through the admin interface

## Technologies Used

- Django 4.2
- Bootstrap 5
- SQLite (default database)
- Python 3.8+ 