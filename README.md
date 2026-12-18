# CareerTrack

CareerTrack is a full-stack career application tracker built with Flask. It helps users manage job applications, track their progress through the hiring process, and view application and interview performance in a dashboard.

## Features

- User registration and login with password hashing
- JWT-based authentication
- Create, view, update, and delete job applications
- Track applications by status: Applied, Interview, Rejected, Offer, or Withdrawn
- Search jobs by company and filter by application status
- Sort and paginate job listings
- Dashboard statistics for application totals and status-based performance rates
- Server-rendered login, registration, and dashboard pages

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite with Flask-SQLAlchemy
- **Authentication:** Flask-JWT-Extended
- **Validation:** Marshmallow
- **Frontend:** HTML, CSS, and JavaScript
- **Password Security:** Werkzeug password hashing

## Project Structure

```text
CarrerTrack/
├── app/
│   ├── models/       # User and job database models
│   ├── routes/       # Authentication, job, dashboard, and UI routes
│   ├── schemas/      # Marshmallow request validation
│   ├── static/       # CSS and JavaScript assets
│   └── templates/    # Flask HTML templates
├── careertrack.db    # SQLite database
├── requirements.txt  # Python dependencies
└── run.py            # Application entry point
```

## Getting Started

### Prerequisites

- Python 3.10 or newer

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/sandeepsharma20/CarrerTrack.git
   cd CarrerTrack
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   On macOS or Linux:

   ```bash
   source .venv/bin/activate
   ```

   On Windows:

   ```bash
   .venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in the project root and set secure secret values:

   ```env
   SECRET_KEY=replace-with-a-random-secret
   JWT_SECRET_KEY=replace-with-a-different-random-secret
   ```

### Run the Application

```bash
python run.py
```

The development server starts at `http://127.0.0.1:5000`.

Open `http://127.0.0.1:5000/ui/` to use the web interface.

## API Overview

All job and dashboard endpoints require a bearer access token:

```http
Authorization: Bearer <access_token>
```

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/auth/register` | Register a user and receive an access token |
| `POST` | `/auth/login` | Authenticate and receive an access token |
| `GET` | `/auth/me` | Get the authenticated user |
| `POST` | `/jobs` | Create a job application |
| `GET` | `/jobs` | List jobs with search, status, sorting, and pagination |
| `GET` | `/jobs/<job_id>` | Get a specific job |
| `PUT` | `/jobs/<job_id>` | Update a job |
| `DELETE` | `/jobs/<job_id>` | Delete a job |
| `GET` | `/dashboard/stats` | Get application totals and performance rates |

Example job-list query:

```text
GET /jobs?search=engineer&status=Interview&page=1&per_page=10&sort_by=created_at&order=desc
```

## Database

The application uses SQLite and creates `careertrack.db` automatically when the app starts. SQLAlchemy models also create any missing tables through `db.create_all()`.

## Development

Run the app with Flask's debug server:

```bash
python run.py
```

## License

No license has been specified for this repository.
