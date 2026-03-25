from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import base64
import cv2
import numpy as np
from ultralytics import YOLO
import torch
import time
import os
from datetime import datetime
from .models import Case
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from email_alert import send_email_alert
from email_config import RECIPIENT_EMAILS

# Optional RAG chatbot import
try:
    from rag_bot.pipeline import pipeline
    RAG_AVAILABLE = True
    print("✅ RAG Chatbot pipeline loaded successfully")
except ImportError as e:
    RAG_AVAILABLE = False
    pipeline = None
    print(f"⚠️ RAG Chatbot not available: {e}")
    print("🔧 Install RAG dependencies: pip install langchain langchain-community langchain-huggingface langchain-groq faiss-cpu")

# Initialize YOLO model - Lazy loading to save memory
model = None
device = 'cuda' if torch.cuda.is_available() else 'cpu'
confidence_threshold = 0.75

def get_model():
    global model
    if model is None:
        model = YOLO("../models/trash_mbari_09072023_640imgsz_50epochs_yolov8.pt")
    return model

# Global variables
last_email_time = 0
EMAIL_COOLDOWN = 120  # 2 minutes cooldown to avoid email spam
clean_frame_count = 0
CLEAN_FRAMES_TO_RESOLVE = 10  # 10 seconds of clean frames at ~30 FPS = 1 minute
CAMERA_LOCATION = "Rajaramnagar, Ishwarpur"  # Hardcoded location
IMAGE_FOLDER = r"C:\Users\satva\Downloads\garbageimages"
os.makedirs(IMAGE_FOLDER, exist_ok=True)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_open_cases(request):
    """Get all open cases for maps display"""
    try:
        open_cases = Case.objects.filter(status='OPEN').values(
            'id', 'location', 'status', 'start_time', 'end_time', 'image'
        )
        
        # Convert queryset to list and format
        cases_list = []
        for case in open_cases:
            case_dict = {
                'id': case['id'],
                'location': case['location'],
                'status': case['status'],
                'start_time': case['start_time'].isoformat() if case['start_time'] else None,
                'end_time': case['end_time'].isoformat() if case['end_time'] else None,
                'image': case['image'].split('/')[-1] if case['image'] else None  # Extract filename from path
            }
            cases_list.append(case_dict)
        
        return Response(cases_list)
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_statistics(request):
    """Get operational statistics for dashboard"""
    try:
        from django.utils import timezone
        from datetime import date
        
        today = timezone.now().date()
        
        # Total Cases - all cases in the system
        total_cases = Case.objects.count()
        
        # Open Cases - all currently open regardless of when created
        open_cases = Case.objects.filter(status='OPEN').count()
        
        # New Cases Today - created today
        new_today = Case.objects.filter(
            status='OPEN',
            start_time__date=today
        ).count()
        
        # Resolved Today - resolved today
        resolved_today = Case.objects.filter(
            status='RESOLVED',
            end_time__date=today
        ).count()
        
        # Pending Before Today - open cases created before today
        pending_before_today = Case.objects.filter(
            status='OPEN',
            start_time__date__lt=today
        ).count()
        
        return Response({
            'total_cases': total_cases,
            'open_cases': open_cases,
            'new_today': new_today,
            'resolved_today': resolved_today,
            'pending_before_today': pending_before_today
        })
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def detect_garbage(request):
    """Detect garbage in uploaded image"""
    global last_email_time, clean_frame_count
    
    try:
        data = json.loads(request.body)
        image_data = data.get("image", "")
        
        if not image_data or "," not in image_data:
            return JsonResponse({
                "status": "error",
                "message": "Invalid image data"
            }, status=400)

        # Decode image
        image_data = base64.b64decode(image_data.split(",")[1])
        np_arr = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return JsonResponse({
                "status": "error",
                "message": "Failed to decode image"
            }, status=400)

        # Perform detection with lazy loading
        detection_model = get_model()
        results = detection_model(frame, device=device, conf=confidence_threshold)
        
        garbage_detections = []
        for r in results:
            boxes = r.boxes
            for box in boxes:
                conf = float(box.conf[0])
                cls = int(box.cls[0])
                
                if cls == 0 and conf > confidence_threshold:  # trash class
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    detection = {
                        'bbox': [x1, y1, x2, y2],
                        'confidence': conf,
                        'class': 'trash'
                    }
                    garbage_detections.append(detection)
                    
                    # Draw bounding box
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(
                        frame,
                        f"Trash {conf:.2f}",
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

        garbage_detected = len(garbage_detections) > 0
        db_action = "none"
        open_case_id = None
        saved_image_path = None

        if garbage_detected:
            clean_frame_count = 0
            
            # Check if there's an open case
            open_case = Case.objects.filter(location=CAMERA_LOCATION, status='OPEN').first()
            
            if open_case is None:
                # Save image and create new case
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"case_{timestamp}.jpg"
                full_filepath = os.path.join(IMAGE_FOLDER, filename)
                db_filepath = f"garbageimages/{filename}"
                
                cv2.imwrite(full_filepath, frame)
                
                new_case = Case.objects.create(
                    location=CAMERA_LOCATION,
                    status='OPEN',
                    image=db_filepath
                )
                db_action = "inserted"
                open_case_id = new_case.id
                saved_image_path = db_filepath
            else:
                open_case_id = open_case.id
                
            # Email logic - Send immediately when garbage is detected
            current_time = time.time()
            if current_time - last_email_time > EMAIL_COOLDOWN:
                try:
                    print(f"🚨 GARBAGE DETECTED! Sending email alert...")
                    # Calculate average confidence from detections
                    avg_confidence = sum(d['confidence'] for d in garbage_detections) / len(garbage_detections) if garbage_detections else 0.0
                    
                    # Save image first if not already saved
                    if not saved_image_path:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"case_{timestamp}.jpg"
                        full_filepath = os.path.join(IMAGE_FOLDER, filename)
                        cv2.imwrite(full_filepath, frame)
                        print(f"📸 Saved new image: {full_filepath}")
                    else:
                        # Use existing image path
                        full_filepath = os.path.join(IMAGE_FOLDER, os.path.basename(saved_image_path))
                        print(f"📸 Using existing image: {full_filepath}")
                    
                    print(f"📁 Image exists: {os.path.exists(full_filepath)}")
                    
                    success = send_email_alert(
                        location=CAMERA_LOCATION,
                        image_path=full_filepath,
                        detection_confidence=avg_confidence
                    )
                    
                    if success:
                        last_email_time = current_time
                        print(f"✅ Email alert sent successfully to {len(RECIPIENT_EMAILS)} recipients")
                    else:
                        print(f"❌ Email alert failed")
                        
                except Exception as e:
                    print(f"❌ Email failed: {e}")
            else:
                print(f"⏰ Email cooldown active. Next email in {int(EMAIL_COOLDOWN - (current_time - last_email_time))} seconds (2 minutes)")
        else:
            clean_frame_count += 1
            
            # Resolve case after enough clean frames
            if clean_frame_count >= CLEAN_FRAMES_TO_RESOLVE:
                open_case = Case.objects.filter(location=CAMERA_LOCATION, status='OPEN').first()
                if open_case:
                    open_case.status = 'RESOLVED'
                    open_case.end_time = datetime.now()
                    open_case.save()
                    db_action = "resolved"
                    clean_frame_count = 0

        # Encode result image
        _, buffer = cv2.imencode('.jpg', frame)
        frame_base64 = base64.b64encode(buffer).decode("utf-8")

        return JsonResponse({
            "status": "garbage" if garbage_detected else "clean",
            "image": frame_base64,
            "detections": garbage_detections,
            "detection_count": len(garbage_detections),
            "db_action": db_action,
            "open_case_id": open_case_id,
            "saved_image_path": saved_image_path,
            "clean_frame_count": clean_frame_count
        })

    except Exception as e:
        print(f"Detection error: {e}")
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)

# RAG Chatbot View
class ChatView(APIView):
    """
    RAG Chatbot API View
    Handles chat queries using the RAG pipeline
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        """
        Handle chat message and return RAG response
        
        Expected request:
        {
            "message": "user question"
        }
        
        Returns:
        {
            "response": "answer from RAG"
        }
        """
        # Get message from request (support both 'message' and 'query' for compatibility)
        message = request.data.get('message') or request.data.get('query')
        
        if not message:
            return Response({'error': 'Message is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if RAG is available
        if not RAG_AVAILABLE or pipeline is None:
            return Response({
                'response': 'RAG Chatbot is currently unavailable. Please install the required dependencies: langchain langchain-community langchain-huggingface langchain-groq faiss-cpu'
            }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        try:
            # Use the RAG pipeline to get answer
            answer = pipeline.ask(message)
            return Response({'response': answer}, status=status.HTTP_200_OK)
        except Exception as e:
            print(f"RAG Chatbot error: {e}")
            return Response({'error': 'Sorry, I encountered an error. Please try again.'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
