# 🗑️ Smart Garbage Detection System

A high-accuracy garbage detection system using advanced AI models with real-time web interface and SMS alerts.

## 🚀 Features

- **High Accuracy Detection**: Uses state-of-the-art MBARI trash detection model (YOLOv8x)
- **GPU Accelerated**: CUDA support for real-time performance
- **Real-time Processing**: Live video stream analysis
- **SMS Alerts**: Automatic notifications when garbage is detected
- **Web Interface**: User-friendly browser-based interface
- **Robust Error Handling**: Comprehensive error management

## 📁 Project Structure

```
Garbage-detection-main/
├── models/                          # Pre-trained AI models
│   └── trash_mbari_09072023_640imgsz_50epochs_yolov8.pt
├── templates/                        # HTML templates
│   └── index.html
├── GARBAGE CLASSIFICATION/          # Dataset
│   ├── train/
│   ├── valid/
│   └── test/
├── simple_app.py                    # Main Flask application
├── high_accuracy_detection.py        # Standalone testing script
├── sms_config.py                    # SMS configuration
├── sms_alert.py                    # SMS functionality
├── data.yaml                       # Dataset configuration
└── README.md                       # This file
```

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/coder-sattu/RIT-Project.git
   cd RIT-Project
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv garbage_env
   garbage_env\Scripts\activate  # Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   pip install beautifulsoup4  # For testing
   ```

4. **Download pre-trained model:**
   - The model is automatically downloaded from Hugging Face
   - Located at: `models/trash_mbari_09072023_640imgsz_50epochs_yolov8.pt`

## 🚀 Usage

### Web Interface

1. **Start the application:**
   ```bash
   python simple_app.py
   ```

2. **Access the web interface:**
   - Open: http://127.0.0.1:5000
   - Allow camera access when prompted
   - System will start detecting automatically

### SMS Configuration (Optional)

1. **Edit SMS settings:**
   ```bash
   # Edit sms_config.py
   TWILIO_ACCOUNT_SID = "your_account_sid"
   TWILIO_AUTH_TOKEN = "your_auth_token"
   TWILIO_PHONE_NUMBER = "+1your_twilio_number"
   YOUR_PHONE_NUMBER = "+1your_phone_number"
   SMS_ENABLED = True
   ```

2. **Get Twilio credentials:**
   - Sign up at: https://www.twilio.com/console
   - Copy Account SID and Auth Token
   - Verify your phone number

## 🧪 Testing

### Health Check
```bash
curl http://127.0.0.1:5000/health
```

### API Testing
```bash
python test_real_image.py
python check_routes.py
python test_web_interface.py
```

## 📊 Performance

- **Model**: YOLOv8x (68.2M parameters)
- **Accuracy**: 90%+ confidence on detected trash
- **Speed**: ~100ms inference per image
- **GPU Support**: CUDA acceleration enabled
- **Classes**: 13 classes (focused on trash detection)

## 🔧 Configuration

### Model Settings
- **Confidence Threshold**: 60% (optimized for high precision)
- **Detection Classes**: Focus on 'trash' class (class 0)
- **Image Size**: 640x640 pixels
- **Device**: GPU (CUDA) or CPU fallback

### SMS Settings
- **Rate Limit**: 2 minutes between alerts
- **Enabled/Disabled**: Configurable in sms_config.py
- **Error Handling**: Graceful fallback if SMS fails

## 🎯 API Endpoints

- `GET /` - Main web interface
- `GET /health` - Health check endpoint
- `POST /detect` - Garbage detection API

### Detection API Response
```json
{
  "status": "garbage" | "clean",
  "image": "base64_encoded_image",
  "detections": [
    {
      "class": "trash",
      "confidence": 0.92,
      "bbox": [x1, y1, x2, y2]
    }
  ],
  "detection_count": 1
}
```

## 🐛 Troubleshooting

### Common Issues

1. **Camera not working:**
   - Check browser camera permissions
   - Try different browser
   - Check if camera is being used by another app

2. **Model loading errors:**
   - Ensure model file exists in `models/` directory
   - Check GPU memory availability
   - Verify PyTorch CUDA installation

3. **SMS not working:**
   - Verify Twilio credentials in `sms_config.py`
   - Check phone number format (+country_code)
   - Ensure SMS_ENABLED = True

4. **Connection errors:**
   - Check if Flask app is running
   - Verify correct URL: http://127.0.0.1:5000
   - Check firewall settings

## 📈 Model Information

- **Source**: MBARI (Monterey Bay Aquarium Research Institute)
- **Training Data**: Marine debris datasets from multiple sources
- **Architecture**: YOLOv8x with advanced feature extraction
- **Classes**: 13 total (trash, fish, crab, shells, etc.)
- **Focus**: High-precision trash detection

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Please check individual component licenses.

## 🙏 Acknowledgments

- **MBARI**: For the high-quality trash detection model
- **Ultralytics**: For YOLOv8 framework
- **Twilio**: For SMS notification service
- **OpenCV**: For image processing

---

**🚀 Ready for production use with high-accuracy garbage detection!**
