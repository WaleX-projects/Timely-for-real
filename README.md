# Timely

**University Attendance Management System**

Timely is a university attendance management system that uses facial recognition and liveness verification to support student attendance tracking.

The backend is built with FastAPI, PostgreSQL, Qdrant, and computer vision models. It separates student identity records, staff authentication, biometric templates, and attendance records.

> **Project status:** Prototype / Active Development

## Features

### Student Management
- Store and manage university student records.
- Verify students using their matriculation number and registered full name.
- Manage student academic information and status.
- Students do not need user accounts or passwords.

### Staff Authentication
- Teachers and administrators authenticate using Supabase Auth.
- Email magic-link authentication.
- Staff roles and permissions are managed through PostgreSQL profiles.
- Role-based access control for administrative and teaching operations.

### Facial Recognition
- Face detection using InsightFace.
- Facial embedding extraction using ArcFace.
- 512-dimensional facial embeddings.
- Facial template storage and similarity search using Qdrant.
- Support for multiple facial templates per student at the database level.

### Liveness Detection
- MiniFASNetV2 ONNX model for passive anti-spoofing checks.
- Detection intended to help distinguish live faces from presentation attacks.
- Additional active liveness challenges are planned.

### Attendance Management
- Attendance sessions associated with courses.
- Student identity verification before attendance recording.
- Course enrollment verification.
- Attendance records and failed verification attempts.

Some attendance features are still under development.

## Technology Stack

| Component | Technology |
|---|---|
| Backend API | FastAPI |
| Programming Language | Python |
| Database | PostgreSQL |
| Database Hosting | Supabase |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | Supabase Auth |
| Vector Database | Qdrant |
| Face Detection | InsightFace / SCRFD |
| Face Recognition | ArcFace |
| Anti-Spoofing | MiniFASNetV2 |
| Model Runtime | ONNX Runtime |
| Image Processing | OpenCV |
| Package Management | uv |

## Architecture

Timely uses PostgreSQL as its primary database and Qdrant as its facial-vector database.

### PostgreSQL

PostgreSQL stores the application's structured records:

- Students
- Staff profiles
- Departments
- Courses
- Teacher-course assignments
- Student enrollments
- Classrooms
- Class schedules
- Attendance sessions
- Attendance records
- Student facial-template references

PostgreSQL is the source of truth for student identity and attendance.

### Qdrant

Qdrant stores facial embeddings used for similarity search.

The facial collection uses:

- Collection: `student_faces`
- Vector dimension: `512`
- Distance metric: Cosine similarity

Each vector contains metadata identifying the associated student, model version, and template status.

Qdrant does not replace PostgreSQL. PostgreSQL stores the relationship between a student and their biometric templates.

## Student Registration Flow

Students do not create accounts or authenticate through Supabase Auth.

The biometric registration process is:

1. Student provides their matriculation number and full name.
2. Backend checks the details against the university's existing student records.
3. Backend checks whether an active facial template already exists.
4. Student submits a face image.
5. Vision pipeline detects the face and performs liveness verification.
6. ArcFace generates a facial embedding.
7. Qdrant checks for a possible duplicate face.
8. The embedding is stored in Qdrant.
9. PostgreSQL stores the corresponding biometric reference.

The university registry must already contain the student's record before biometric registration.

## Staff Authentication Flow

Only teachers and administrators authenticate.

1. Staff member requests a magic link.
2. Supabase sends the authentication email.
3. Staff member follows the link.
4. Frontend receives the authentication session.
5. FastAPI validates the Supabase JWT.
6. Backend retrieves the staff profile from PostgreSQL.
7. Permissions are determined using the database role.

Staff permissions are not determined by user-editable authentication metadata.

## Project Structure

```text
app/
├── api/
│   └── v1/
│       ├── endpoints/
│       │   ├── auth.py
│       │   ├── students.py
│       │   └── student_registration.py
│       └── router.py
│
├── core/
│   ├── config.py
│   ├── security.py
│   └── dependencies.py
│
├── db/
│   └── session.py
│
├── models/
│   ├── base.py
│   ├── student.py
│   └── student_face.py
│
├── schemas/
│   ├── student.py
│   └── student_registration.py
│
├── vision/
│   ├── config.py
│   ├── pipeline.py
│   ├── face_recognition/
│   ├── anti_spoofing/
│   └── weights/
│       └── minifasnet_v2.onnx
│
├── vector/
│   └── qdrant.py
│
└── main.py

alembic/
├── versions/
└── env.py

.env
.env.example
.gitignore
pyproject.toml
uv.lock
README.md
```

The structure may expand as additional API modules are implemented.

## Requirements

Before running the backend, install:

- Python version compatible with the dependencies in `pyproject.toml`.
- uv
- PostgreSQL database or Supabase PostgreSQL.
- Qdrant Cloud or a persistent Qdrant instance.
- Git

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
```

Enter the project directory:

```bash
cd timely
```

Install dependencies:

```bash
uv sync
```

`uv sync` creates or updates the virtual environment and installs dependencies declared in `pyproject.toml` and `uv.lock`.

## Environment Variables

Create a `.env` file in the project root.

```env
APP_NAME="Timely API"
API_V1_PREFIX="/api/v1"

DATABASE_URL="YOUR_POSTGRESQL_CONNECTION_STRING"

SUPABASE_URL="YOUR_SUPABASE_PROJECT_URL"
SUPABASE_JWT_SECRET="YOUR_JWT_SECRET_IF_REQUIRED"

FRONTEND_URL="http://localhost:5173"
CORS_ORIGINS='["http://localhost:5173"]'

QDRANT_URL="YOUR_QDRANT_CLUSTER_URL"
QDRANT_API_KEY="YOUR_QDRANT_API_KEY"

FACE_VECTOR_SIZE=512
```

Use the actual environment variables required by your configuration. Never commit real credentials or API keys.

Keep `.env.example` in Git with placeholder values.

## Running the Application

Start the development server:

```bash
uv run uvicorn app.main:app --reload
```

What the command does:

- `uv run`: Runs a command inside the project's managed environment.
- `uvicorn`: Starts the ASGI server.
- `app.main:app`: Loads the `app` FastAPI instance from `app/main.py`.
- `--reload`: Restarts the development server when source files change.

The API should be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative documentation:

```text
http://127.0.0.1:8000/redoc
```

Health check:

```text
http://127.0.0.1:8000/health
```

## API Endpoints

The following endpoints are implemented in the current backend work:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API health check |
| GET | `/api/v1/auth/me` | Retrieve authenticated staff profile |
| POST | `/api/v1/students` | Create a student registry record |
| GET | `/api/v1/students` | List students |
| GET | `/api/v1/students/matric/{matric_number}` | Find student by matriculation number |
| GET | `/api/v1/students/{student_id}` | Retrieve a student |
| PATCH | `/api/v1/students/{student_id}` | Update student information |
| PATCH | `/api/v1/students/{student_id}/status` | Update student status |
| POST | `/api/v1/student-registration/check` | Verify student registration eligibility |
| POST | `/api/v1/student-registration/enroll` | Register a student's facial template |

Some endpoints require staff authentication and administrator permissions. Student biometric registration endpoints are designed for the student-facing registration flow.

## Biometric Model Files

The vision pipeline uses pretrained model files.

Current model components:

- InsightFace `buffalo_l` for face detection and recognition.
- MiniFASNetV2 ONNX for passive anti-spoofing.

The ONNX weights are located in:

```text
app/vision/weights/
```

The model weights are required at runtime unless the deployment process downloads them separately.

**Licensing:** Check the licences of the pretrained model weights and their source repositories before commercial deployment. The licence of a Python package does not automatically cover its pretrained weights.

## Important Security Considerations

Facial data is sensitive biometric information. The system must:

- Never trust facial embeddings or liveness results submitted by clients.
- Perform face matching on the backend.
- Verify student status and course enrollment before recording attendance.
- Protect biometric data in transit and at rest.
- Restrict access to student biometric records.
- Support biometric revocation and controlled deletion.
- Avoid exposing facial embeddings through public API responses.
- Use appropriate retention and consent policies.
- Protect registration and attendance endpoints against abuse.

The current anti-spoofing implementation is a prototype. It must be tested against real-world presentation attacks before being considered suitable for production.

## Development Status

| Component | Status |
|---|---|
| FastAPI application | Implemented |
| PostgreSQL connection | Implemented |
| Supabase JWT authentication | Implemented |
| Staff role dependencies | Implemented |
| Student registry API | Implemented |
| Qdrant integration | Implemented |
| Facial recognition pipeline | Prototype |
| Passive anti-spoofing | Prototype |
| Student biometric registration | Prototype |
| Course management | Planned |
| Enrollment management | Planned |
| Classroom and schedule management | Planned |
| Attendance session management | Planned |
| Attendance verification | Planned |
| Attendance reporting | Planned |

## Contributing

Contributions and improvements are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test your changes.
5. Submit a pull request.

## Disclaimer

Timely is currently under active development. It is not yet a production-ready university attendance system.

Its biometric verification, anti-spoofing, security, and attendance workflows require further testing and validation before deployment in a real university environment.
