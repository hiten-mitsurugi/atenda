# Atenda

A comprehensive alumni social media and management system built with Vue.js and Django.

## Features

- **User Authentication**: Secure registration and login system with token-based authentication
- **Alumni Profiles**: Detailed user profiles with education background, career information, and contact details
- **Social Feed**: Share posts, like, and comment on updates from fellow alumni
- **Events Management**: Create, discover, and register for alumni events and reunions
- **Connections**: Build your professional network by connecting with other alumni
- **Direct Messaging**: Private messaging system for one-on-one communication
- **Alumni Directory**: Search and filter alumni by graduation year, major, and more

## Tech Stack

### Backend
- Django 5.2
- Django REST Framework
- SQLite (development) / PostgreSQL (production)
- Token-based Authentication

### Frontend
- Vue.js 3
- Vue Router
- Pinia (State Management)
- Axios (HTTP Client)
- Vite (Build Tool)

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create a superuser (optional):
```bash
python manage.py createsuperuser
```

6. Start the development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:5173/`

## API Endpoints

### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout

### Users
- `GET /api/users/` - List all users
- `GET /api/users/{id}/` - Get user details
- `GET /api/users/me/` - Get current user
- `PATCH /api/users/update_profile/` - Update current user profile

### Posts
- `GET /api/posts/` - List all posts
- `POST /api/posts/` - Create a new post
- `GET /api/posts/{id}/` - Get post details
- `POST /api/posts/{id}/like/` - Like/unlike a post
- `POST /api/posts/{id}/comment/` - Add a comment

### Events
- `GET /api/events/` - List all events
- `POST /api/events/` - Create a new event
- `GET /api/events/{id}/` - Get event details
- `POST /api/events/{id}/register/` - Register/unregister for an event
- `GET /api/events/{id}/attendees/` - Get event attendees

### Connections
- `GET /api/connections/` - List user connections
- `POST /api/connections/` - Create connection request
- `POST /api/connections/{id}/accept/` - Accept connection
- `POST /api/connections/{id}/reject/` - Reject connection
- `GET /api/connections/pending/` - Get pending requests

### Messages
- `GET /api/messages/` - List all messages
- `POST /api/messages/` - Send a message
- `GET /api/messages/conversation/?user_id={id}` - Get conversation
- `GET /api/messages/unread/` - Get unread count

## Environment Variables

### Backend
- `DJANGO_SECRET_KEY` - Django secret key (required in production)
- `DJANGO_DEBUG` - Debug mode (default: True)
- `DJANGO_ALLOWED_HOSTS` - Comma-separated allowed hosts

### Frontend
- `VITE_API_URL` - Backend API URL (default: http://localhost:8000/api)

## Running Tests

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Build
```bash
cd frontend
npm run build
```

## Project Structure

```
atenda/
├── backend/
│   ├── backend/          # Django project settings
│   ├── alumni/           # Main application
│   │   ├── models.py     # Database models
│   │   ├── views.py      # API views
│   │   ├── serializers.py # DRF serializers
│   │   ├── urls.py       # URL routing
│   │   └── tests.py      # Unit tests
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── views/        # Vue components
│   │   ├── stores/       # Pinia stores
│   │   ├── services/     # API services
│   │   └── router/       # Vue Router config
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## License

This project is licensed under the MIT License.
