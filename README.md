# AI Chatbot - ChatGPT Style Interface

A modern, ChatGPT-like web interface for an AI chatbot with conversation history storage.

## Features

- 🎨 **ChatGPT-like UI**: Beautiful, modern interface inspired by ChatGPT
- 💾 **History Storage**: All conversations are saved and can be accessed later
- 🔄 **Conversation Management**: Create, view, and delete conversations
- 📱 **Responsive Design**: Works on desktop and mobile devices
- ⚡ **Fast API**: Built with FastAPI for high performance
- 🗄️ **SQLite Database**: Lightweight database for conversation storage

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Application

1. Start the FastAPI server:
```bash
python app/main.py
```

Or using uvicorn directly:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. Open your browser and navigate to:
```
http://localhost:8000
```

## API Endpoints

### Chat
- `POST /api/v1/chat` - Send a message and get a response
- Request body: `{"message": "your message", "conversation_id": "optional"}`

### Conversations
- `GET /api/v1/conversations` - Get all conversations
- `GET /api/v1/conversations/{id}` - Get a specific conversation with messages
- `DELETE /api/v1/conversations/{id}` - Delete a conversation
- `PUT /api/v1/conversations/{id}/title` - Update conversation title

## Database Schema

The application uses SQLite with two main tables:

- **conversations**: Stores conversation metadata
  - id, title, created_at, updated_at, is_active, is_deleted, deleted_at

- **messages**: Stores individual messages
  - id, conversation_id, role, content, created_at

## Customization

### Replace Chatbot Logic

Edit the `get_chatbot_response()` function in `app/main.py` to integrate with:
- OpenAI API
- Your custom ML model
- Other AI services

### Styling

Modify `static/styles.css` to customize the appearance.

## Project Structure

```
Ai_Chatbord/
├── app/
│   └── main.py          # FastAPI application
├── static/
│   ├── index.html       # Frontend HTML
│   ├── styles.css       # Styling
│   └── script.js        # Frontend JavaScript
├── requirements.txt     # Python dependencies
├── chat_history.db      # SQLite database (created automatically)
└── README.md           # This file
```

## License

MIT License

