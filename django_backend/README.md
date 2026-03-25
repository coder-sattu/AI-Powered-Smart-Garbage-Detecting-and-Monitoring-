# Django Backend for Smart Garbage Detection System

A Django REST API backend for handling garbage detection with real-time statistics and case management.

## Features

- **REST API endpoints** for garbage detection and statistics
- **Real-time statistics** - Total cases, active cases, resolved cases
- **Database integration** with MySQL for case management
- **YOLO model integration** for garbage detection
- **CORS support** for React frontend
- **Automatic case resolution** after consecutive clean frames

## API Endpoints

### GET /api/statistics/
Returns real-time statistics for the dashboard:
```json
{
    "total_cases": 12,
    "active_cases": 3,
    "resolved_cases": 8,
    "critical_cases": 0
}
```

### POST /api/detect/
Accepts image data for garbage detection:
```json
{
    "image": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ..."
}
```

Response:
```json
{
    "status": "garbage" | "clean",
    "image": "base64_encoded_result_image",
    "detections": [...],
    "detection_count": 2,
    "db_action": "inserted" | "resolved" | "none",
    "open_case_id": 123,
    "saved_image_path": "garbageimages/case_20230322_143022.jpg",
    "clean_frame_count": 5
}
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure database settings in `garbage_detection/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'Hackathon',
        'USER': 'root',
        'PASSWORD': 'Root@123',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

3. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

4. Start the server:
```bash
python manage.py runserver 8000
```

## Database Schema

### Cases Table
- `id` - Primary key
- `location` - Camera location (string)
- `status` - 'OPEN' or 'RESOLVED'
- `start_time` - When case was created
- `end_time` - When case was resolved (nullable)
- `image` - Path to saved image (nullable)

## Model Configuration

- **YOLO Model**: `models/trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`
- **Confidence Threshold**: 0.75
- **Device**: CPU (auto-detects GPU if available)
- **Clean Frames to Resolve**: 10 consecutive clean frames

## Environment Variables

- `CAMERA_LOCATION` - Default location for cases (default: "Unknown Location")

## Integration with Frontend

The React frontend (running on port 3000) communicates with this backend:
- Statistics update every 30 seconds
- Detection requests every 2 seconds when active
- CORS configured for localhost:3000

## Dependencies

- Django 4.2.7
- Django REST Framework 3.14.0
- django-cors-headers 4.3.1
- mysql-connector-python 8.2.0
- ultralytics 8.0.196
- opencv-python 4.8.1.78
- torch 2.0.1
- numpy 1.24.3
