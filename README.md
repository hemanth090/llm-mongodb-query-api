# LLM to MongoDB Query API

A FastAPI backend that converts natural language questions into MongoDB queries using **Gemini 2.5 Flash LLM**.

## Features
- 🤖 **LLM-Powered**: Uses Gemini 2.5 Flash to understand questions
- 🔒 **Read-Only**: No destructive operations allowed
- 🛡️ **Secure**: Blocks delete/update/insert attempts with "Nice Try!"

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create `.env` file:**
   ```
   MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/dbname
   DATABASE_NAME=finhub
   GEMINI_API_KEY=your_gemini_api_key
   ```

3. **Run server:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Test:** http://localhost:8000/ask?q=show%20all%20holdings

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /ask?q=...` | Ask a question in natural language |
| `GET /examples` | Get example queries |
| `GET /health` | Health check |

## Example Queries
- `show all holdings`
- `find ICICI funds`
- `show small cap funds`
- `market value greater than 100000`
- `show funds with profit`
