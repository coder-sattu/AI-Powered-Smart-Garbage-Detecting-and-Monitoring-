import os
import psycopg2
import psycopg2.extras
from datetime import datetime
import cv2

# =========================
# Configuration
# =========================
DB_CONFIG = {
    "host": "localhost",
    "user": "postgres",
    "password": "Pass1234",
    "database": "Hackathon",
    "port": 5432
}

# Save actual files here
IMAGE_FOLDER = os.path.expanduser("~/Downloads/garbageimages")
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# if clean frames count reaches this, resolve the case
# Number of consecutive clean detections required before resolving a case
CLEAN_FRAMES_TO_RESOLVE = 10


def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_open_case_id(location):
    """Get open case ID for a specific location"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        SELECT id
        FROM cases
        WHERE location = %s AND status = 'OPEN'
        ORDER BY start_time DESC
        LIMIT 1
        """
        cursor.execute(query, (location,))
        row = cursor.fetchone()

        cursor.close()
        conn.close()

        return row[0] if row else None

    except Exception as e:
        print(f"Failed to fetch open case: {e}")
        return None


def insert_case(location, image_db_path):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO cases (location, status, start_time, image)
        VALUES (%s, %s, %s, %s)
        """
        values = (location, "OPEN", datetime.now(), image_db_path)

        cursor.execute(query, values)
        conn.commit()

        cursor.execute("SELECT lastval()")
        inserted_id = cursor.fetchone()[0]

        cursor.close()
        conn.close()

        print(f"New case inserted with id {inserted_id}")
        return inserted_id

    except Exception as e:
        print(f"Database insert failed: {e}")
        return None


def resolve_case(case_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
        UPDATE cases
        SET status = %s, end_time = %s
        WHERE id = %s
        """
        values = ("RESOLVED", datetime.now(), case_id)

        cursor.execute(query, values)
        conn.commit()

        cursor.close()
        conn.close()

        print(f"Case {case_id} resolved successfully.")

    except Exception as e:
        print(f"Failed to resolve case: {e}")


def save_detection_image(frame):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"case_{timestamp}.jpg"

    full_filepath = os.path.join(IMAGE_FOLDER, filename)

    # Save only relative reference in DB
    db_filepath = f"garbageimages/{filename}"

    cv2.imwrite(full_filepath, frame)
    return db_filepath


def get_camera_locations():
    """Get all camera locations with their current status"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

        query = """
        SELECT 
            c.id,
            c.name,
            c.latitude,
            c.longitude,
            c.description,
            COUNT(CASE WHEN cs.status = 'OPEN' THEN 1 END) as active_cases,
            MAX(cs.start_time) as last_detection
        FROM cameras c
        LEFT JOIN cases cs ON c.name = cs.location
        GROUP BY c.id, c.name, c.latitude, c.longitude, c.description
        ORDER BY c.name
        """
        cursor.execute(query)
        cameras = cursor.fetchall()

        cursor.close()
        conn.close()

        return cameras

    except Exception as e:
        print(f"Failed to fetch camera locations: {e}")
        return []


def get_cases_by_location(location):
    """Get all cases for a specific location"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

        query = """
        SELECT id, location, start_time, end_time, status, image
        FROM cases
        WHERE location = %s
        ORDER BY start_time DESC
        """
        cursor.execute(query, (location,))
        cases = cursor.fetchall()

        cursor.close()
        conn.close()

        return cases

    except Exception as e:
        print(f"Failed to fetch cases for location {location}: {e}")
        return []
