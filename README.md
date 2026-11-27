# Speech to Text – Real-Time Multilingual Transcription

A web-based speech-to-text application that captures live audio and converts speech into text in real time. The application is designed to support multilingual conversations, including mixed Hindi and English speech.

It also stores transcription records in a relational database and provides a dashboard to manage transcription history.

## Features

- **Real-Time Transcription:** Capture microphone audio and receive transcription results through WebSocket communication.
- **Multilingual Speech:** Designed for conversations containing multiple languages, including Hindi and English.
- **Transcription History:** View previously saved transcription records.
- **CRUD Operations:**
  - Create transcription records.
  - Read and search transcription history.
  - Update existing transcriptions.
  - Delete transcription records.
- **Database Integration:** SQLAlchemy supports SQLite for local development and PostgreSQL for cloud deployment.
- **Cloud Deployment:** Docker-based deployment support.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Real-time Communication | WebSocket |
| Speech Transcription | Google Gemini Live API |
| ORM | SQLAlchemy |
| Local Database | SQLite |
| Deployment Database | PostgreSQL |
| Containerization | Docker |
| Cloud Platform | Render |

## Project Structure

```text
procucev-speech-to-text/
│
├── main.py                 # FastAPI application and backend APIs
├── static/
│   └── index.html          # Frontend application
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker configuration
├── .dockerignore           # Docker build exclusions
├── .gitignore              # Git exclusions
├── .env                    # Local environment variables (not committed)
└── README.md               # Project documentation
```

## Prerequisites

- Python 3.10 or later
- Google Gemini API key with access to the configured Live API model
- Git
- Docker (optional, for containerized execution)

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/procucev-speech-to-text.git
cd procucev-speech-to-text
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Linux / macOS:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-transcribe-live
```

For local development, the application defaults to SQLite:

```text
sqlite:///./transcripts.db
```

You do not need to configure `DATABASE_URL` for local SQLite development.

### 5. Run the application

```bash
uvicorn main:app --reload
```

Open the application in your browser:

```text
http://127.0.0.1:8000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/transcriptions` | Retrieve all transcription records |
| GET | `/api/transcriptions?q=keyword` | Search transcription records |
| POST | `/api/transcriptions` | Create a transcription |
| PUT | `/api/transcriptions/{tid}` | Update a transcription |
| DELETE | `/api/transcriptions/{tid}` | Delete a transcription |
| WebSocket | `/ws/transcribe` | Stream audio and receive live transcription |

## Database Configuration

The application uses SQLAlchemy to manage database operations.

**Local development:**

SQLite is used by default. Transcription records are stored in `transcripts.db`.

**Cloud deployment:**

Set the `DATABASE_URL` environment variable to your PostgreSQL connection URL.

The application automatically selects PostgreSQL when this variable is configured.

## Docker

Build the Docker image:

```bash
docker build -t procucev-speech-to-text .
```

Run the container:

```bash
docker run -p 8000:8000 \
  -e GEMINI_API_KEY=your_gemini_api_key \
  procucev-speech-to-text
```

For deployment, configure the required environment variables in your cloud platform.

## Deployment

The application is deployed using Render with Docker.

Configure these environment variables in the Render dashboard:

- `GEMINI_API_KEY`
- `DATABASE_URL`
- `GEMINI_MODEL` (optional; the application has a default)

Use the PostgreSQL Internal Database URL for the `DATABASE_URL` variable when the database and web service are in the same Render region.

## Security

- API keys are stored in environment variables.
- The `.env` file is excluded from Git.
- Database credentials should not be committed to the repository.
- Production secrets should be configured through the cloud platform's environment settings.

## Future Improvements

- Add automated backend and API tests.
- Improve language identification and transcription accuracy.
- Add user authentication and access control.
- Add pagination and advanced filtering for transcription history.
- Improve error handling and connection recovery for live audio streaming.

## Screenshot
<img width="1247" height="631" alt="image" src="https://github.com/user-attachments/assets/1f9b2545-1d37-41b0-b7d9-0cbe3da215b7" />
<img width="1243" height="557" alt="image" src="https://github.com/user-attachments/assets/4e3b7b03-41e1-4ddd-8073-5280ec8b5671" />





## Author

**Sai Dhamini T.Y.**

Developed as part of the Full Stack Generative AI Engineer hiring assignment for Procucev Enterprise Solutions Pvt. Ltd.
