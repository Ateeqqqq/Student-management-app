# CampusDesk — Student Management System (Desktop)

An independently rewritten and expanded Python/Tkinter desktop student-record manager, based on the feature idea of the public Student Management System repository by TechyAnkit7.

## Features
- Add, edit, search, and delete student records
- Undergraduate (UG) and Postgraduate (PG) categories
- Student ID, name, age, course, year/semester or research topic, phone, and email
- SQLite database (`students.db`) created automatically
- Dashboard counts for total, UG, and PG students
- Export records to CSV
- Input validation and duplicate-ID protection

## Requirements
- Python 3.9 or newer
- Tkinter (included with most standard Python installations)
- No third-party Python packages required

## Run on Windows
1. Install Python from https://www.python.org/downloads/ (enable **Add Python to PATH**).
2. Extract the ZIP file.
3. Double-click `run_windows.bat`.

Or open a terminal in this folder and run:

```bash
python student_management.py
```

## Data and backup
The app creates `students.db` in the same folder. Copy this file to back up student records. Do not delete it unless you intend to reset the database.

## Original project / attribution
The feature concept was inspired by: https://github.com/TechyAnkit7/Student-Management-System
This version is a new implementation and expanded desktop application. Retain attribution and comply with the original repository's license and the author's permission when submitting or redistributing derivative work. Do not claim authorship of the original project.
