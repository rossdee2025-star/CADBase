# Cadbase

AutoCAD automation API with ChatGPT integration and FastAPI backend.

## Features

- RESTful API for AutoCAD automation
- Natural language processing with ChatGPT
- Real-time updates via WebSocket
- JWT Authentication and security
- SQLite database for persistent storage

## Requirements

- Python 3.8+
- AutoCAD 2018+ (with COM interface support)
- Windows OS (for AutoCAD COM interface)
- OpenAI API key for ChatGPT integration (from https://platform.openai.com/api-keys)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/cadbase.git
cd cadbase
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```env
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-api-key
```

## Usage

1. Start the server:
```bash
uvicorn app.main:app --reload
```

2. Access the API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### AutoCAD Operations
- POST `/api/autocad/draw/line` - Draw a line
- POST `/api/autocad/command` - Execute AutoCAD command

### Codex Integration
- POST `/api/codex/translate` - Translate natural language to AutoCAD commands

### WebSocket
- WS `/ws` - Real-time AutoCAD updates

## Security

The API uses JWT tokens for authentication. Include the token in the Authorization header:
```
Authorization: Bearer {your_access_token}
```

## License

MIT# CADBase
