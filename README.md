# Pine Ridge Golf Club Management System

## Project Overview

Pine Ridge Golf Club is a web-based golf club management system developed for CS3311 - Secure Client Server Web Development at Idaho State University.

The system allows members to browse golf courses, reserve tee times, register for tournaments, view tournament results, and manage their membership information. The application connects to a PostgreSQL database to store and retrieve information.

## Main Features

### Member Management
- Member registration and login
- Real-time email availability checking using AJAX
- AJAX login with dynamic error messages without refreshing the page
- Secure logout
- View and edit personal information
- Change password
- View personal reservations and tournament history

### Golf Courses
- Browse three different golf courses
- View course information, including par, yardage, and number of holes

### Tee Time Reservations
- Automatically generated tee times for the next 14 days
- Tee times available at 10-minute intervals
- Filter tee times by course and date
- Maximum of four players per tee time
- Real-time availability based on stored reservations
- Prevention of duplicate reservations and overbooking
- Minimum 30-minute advance booking requirement
- View and cancel personal reservations

### Tournaments
- Browse upcoming and past tournaments
- Register for upcoming tournaments
- Withdraw from tournaments
- View past tournament results and leaderboards
- Automatic ranking of sample tournament scores, including tied positions
- View personal tournament history

## Technologies Used

- Python 3.15
- Flask
- PostgreSQL 18
- Psycopg
- HTML
- CSS
- JavaScript
- AJAX (Fetch API and async/await)
- JSON
- Jinja2
- Visual Studio Code
- DBeaver
- Git and GitHub

## AJAX Implementation

The application uses JavaScript and AJAX to improve client-server communication without requiring full page reloads.

### Registration
- Checks email availability while the user enters an email address
- Sends asynchronous requests to the Flask backend using the Fetch API
- Queries PostgreSQL to determine whether an email is already registered
- Displays availability messages without refreshing the page
- Uses a short delay to reduce unnecessary database requests

### Login
- Submits login credentials asynchronously using the Fetch API
- Displays login errors without refreshing the page
- Redirects members to the homepage after successful authentication
- Maintains existing password verification, CSRF protection, and login attempt restrictions

Both features use async/await and JSON responses. All final validation and authentication checks are performed on the server.

## Database Structure

The PostgreSQL database contains eight tables:

| Table | Purpose |
| --- | --- |
| members | Stores member information and account credentials |
| golf_courses | Stores golf course information |
| holes | Stores individual golf hole information |
| tee_times | Stores available tee time slots |
| tee_time_reservations | Stores member reservations |
| tournaments | Stores tournament information |
| tournament_entries | Stores tournament registrations and results |
| login_attempts | Tracks failed login attempts and temporary account lockouts |

Primary keys, foreign keys, unique constraints, and CHECK constraints are used to maintain data integrity.

## Security Features

- Password hashing using Werkzeug
- Parameterized SQL queries to prevent SQL injection
- CSRF token validation for form submissions and AJAX requests
- Session-based authentication
- HTTP-only session cookies
- SameSite cookie protection
- Server-side input validation
- Authentication checks for protected pages
- Ownership checks for personal reservations and tournament entries
- Temporary five-minute login lockout after five failed attempts
- Environment variables for sensitive credentials
- Database transactions and row locking for tee time reservations
- Flask debug mode disabled

The email availability feature reveals whether an email address is registered. For a production deployment, additional rate limiting and privacy protections would be recommended. The application has undergone functional testing but has not undergone a comprehensive security audit.

## Project Structure

```text
PineRidgeGolfClub/
    static/
    templates/
    app.py
    database.py
    test_database.py
    schema.sql
    seed.sql
    requirements.txt
    .env.example
    .gitignore
    README.md
```

## Installation and Setup

### 1. Prerequisites

Install the following software:

- Python 3.15
- PostgreSQL 18
- Git

### 2. Clone the Repository

```bash
git clone https://github.com/andrea-chin/PineRidgeGolfClub.git
cd PineRidgeGolfClub
```

Repository access is required if the repository is private.

### 3. Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Set Up the Database

Create a new PostgreSQL database named:

```text
pineridge_golfclub
```

Using PostgreSQL's psql command-line tool, import the database structure:

```powershell
psql -h localhost -U postgres -d pineridge_golfclub -v ON_ERROR_STOP=1 -f schema.sql
```

Then import the sample data:

```powershell
psql -h localhost -U postgres -d pineridge_golfclub -v ON_ERROR_STOP=1 -f seed.sql
```

If psql is not recognized, use the executable located in the PostgreSQL installation's bin folder.

The SQL files should only be imported into a fresh database.

The sample data includes three golf courses, five tournaments, 24 fictional members, and 44 tournament results.

Tee times are generated automatically by the application.

### 6. Configure Environment Variables

Create a copy of `.env.example` and name it `.env`.

Generate a secret key using:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Update the `.env` file with your PostgreSQL password and generated secret key:

```text
PINERIDGE_DB_PASSWORD=your_postgresql_password
FLASK_SECRET_KEY=your_generated_secret_key
```

The default database connection uses localhost, port 5432, and the PostgreSQL user postgres.

The actual `.env` file is excluded from Git to protect sensitive information.

### 7. Run the Application

```powershell
python app.py
```

Open the following address in a web browser:

```text
http://127.0.0.1:5000/
```

## Testing the Application

Register a new member account through the website to access member features.

The fictional accounts included in the sample data are used for tournament leaderboards and cannot be used to log in.

The following functionality can be tested:

- Registration with an available email address
- AJAX detection of existing email addresses
- Duplicate email registration prevention
- Successful and unsuccessful AJAX login
- Temporary account lockout after five failed login attempts
- Tee time reservations and cancellations
- Duplicate reservation and overbooking prevention
- Tournament registration and withdrawal
- Tournament results and leaderboards
- Profile editing and password changes

The database schema and sample data were also tested using a separate PostgreSQL database.

## Author

Andrea Chin

Idaho State University

CS3311 - Secure Client Server Web Development

Fall 2026