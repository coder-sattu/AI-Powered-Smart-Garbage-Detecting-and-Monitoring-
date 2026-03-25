# AI Agent System for Dynamic Email Delay Management

## 🎯 Overview

This AI agent system reads email replies from authorized personnel and dynamically updates the email alert delay time for the garbage detection system. It uses Groq LLM to extract cleaning time commitments from email replies and stores them in PostgreSQL.

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Gmail IMAP   │───▶│ Email Reader │───▶│ Groq Agent  │───▶│ DB Agent    │───▶│ PostgreSQL  │
└─────────────────┘    └──────────────┘    └─────────────┘    └──────────────┘    └─────────────┘
                                                                              │
                                                                              ▼
                                                                   ┌─────────────────┐
                                                                   │ Auto Reply     │
                                                                   │ (Confirmation) │
                                                                   └─────────────────┘
```

## 📁 Files Created

### Core Modules
1. **`email_reader.py`** - Reads latest email replies using Gmail IMAP
2. **`groq_agent.py`** - Uses Groq LLM to extract cleaning time from emails
3. **`db_agent.py`** - Handles PostgreSQL operations for garbage_reports table
4. **`auto_reply.py`** - Sends automatic confirmation emails
5. **`agent_controller.py`** - Main orchestration logic
6. **`dynamic_delay_integration.py`** - Integration point for existing system

### Configuration
7. **`create_garbage_reports_table.sql`** - PostgreSQL table creation script
8. **`.env.example`** - Environment variables template
9. **`AI_AGENT_README.md`** - This documentation

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables
```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Create Database Table
```bash
psql -U postgres -d Hackathon -f create_garbage_reports_table.sql
```

### 4. Test Individual Components
```bash
# Test email reading
python email_reader.py

# Test Groq agent
python groq_agent.py

# Test database operations
python db_agent.py

# Test auto reply
python auto_reply.py

# Test full integration
python agent_controller.py
```

## 🔧 Integration with Existing System

### Step 1: Update Django Backend
Edit `django_backend/detection/views.py`:

```python
# Add import at top
from dynamic_delay_integration import get_dynamic_email_delay

# Replace hardcoded value
EMAIL_COOLDOWN = get_dynamic_email_delay()  # Instead of EMAIL_COOLDOWN = 120
```

### Step 2: Update Flask App
Edit `app.py`:

```python
# Add import at top
from dynamic_delay_integration import get_dynamic_email_delay

# Replace hardcoded value
EMAIL_COOLDOWN = get_dynamic_email_delay()  # Instead of EMAIL_COOLDOWN = 120
```

## 📊 Database Schema

```sql
CREATE TABLE garbage_reports (
    id SERIAL PRIMARY KEY,
    location TEXT,
    email_subject TEXT,
    email_body TEXT,
    cleaning_days INTEGER,  -- Time in MINUTES
    status TEXT,           -- 'confirmed', 'rejected', 'pending'
    reply_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🤖 AI Agent Workflow

### Input Email Examples
```
"We will clean within 3 mins"      → {"cleaning_days": 3, "status": "confirmed"}
"It will take 2 hours"            → {"cleaning_days": 120, "status": "confirmed"}
"Clean in 1 day"                 → {"cleaning_days": 1440, "status": "confirmed"}
"We cannot clean now"              → {"cleaning_days": 0, "status": "rejected"}
```

### Processing Steps
1. **Read Email**: Latest reply from Gmail inbox
2. **Extract Time**: Groq LLM analyzes and extracts cleaning commitment
3. **Store Data**: Save to PostgreSQL with status and timestamp
4. **Update Delay**: System uses latest confirmed delay value
5. **Send Reply**: Automatic confirmation email sent

### Output Email Example
```
Subject: Cleaning Schedule Recorded - Swachh Vision

Thank you for your response.

We have recorded your cleaning schedule.
Garbage will be cleaned within 3 minutes.

Best Regards,
Swachh Vision Team
```

## 🔄 Running the System

### Development Mode
```bash
# Test single email processing
python agent_controller.py
```

### Production Mode
```bash
# Continuous monitoring (checks every 60 seconds)
python -c "
from agent_controller import AgentController
controller = AgentController()
controller.run_continuous_monitoring(60)
"
```

## 📝 Environment Variables

```bash
# Email Configuration
EMAIL_ADDRESS=lalitachadana4@gmail.com
EMAIL_PASSWORD=your_gmail_app_password

# Groq API
GROQ_API_KEY=your_groq_api_key

# PostgreSQL
DB_NAME=Hackathon
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432
```

## 🧪 Testing

### Test Email Processing
1. Send a test email to trigger garbage alert
2. Reply with cleaning time: "Will clean in 5 minutes"
3. Run: `python agent_controller.py`
4. Check database: `SELECT * FROM garbage_reports ORDER BY reply_date DESC LIMIT 1;`
5. Verify system delay updates

### Test Dynamic Delay
```python
from dynamic_delay_integration import get_dynamic_email_delay
delay = get_dynamic_email_delay()
print(f"Current delay: {delay} minutes")
```

## 🔍 Monitoring & Logs

The system provides detailed logging:
- 📧 Email reading status
- 🤖 Groq API processing
- 💾 Database operations
- 📧 Auto reply sending
- ⏱️ Delay updates

## 🛠️ Troubleshooting

### Common Issues

1. **Gmail IMAP Connection**
   - Enable "Less secure app access" or use App Password
   - Check IMAP is enabled in Gmail settings

2. **Groq API Errors**
   - Verify API key is valid
   - Check rate limits

3. **Database Connection**
   - Verify PostgreSQL is running
   - Check credentials in .env

4. **Email Sending Failures**
   - Use Gmail App Password (not regular password)
   - Check SMTP settings

## 📈 Benefits

- **Dynamic Delays**: System adapts to real-world cleaning schedules
- **AI-Powered**: Intelligent extraction from natural language
- **Automated**: Minimal manual intervention required
- **Trackable**: Complete audit trail in database
- **Responsive**: Quick confirmation emails

## 🔐 Security

- Use Gmail App Passwords (not regular passwords)
- Store credentials in environment variables
- Database connections use SSL
- Error handling prevents credential exposure

## 📞 Support

For issues:
1. Check logs for error details
2. Verify environment variables
3. Test individual components
4. Check database connectivity

---

**System Status**: Production Ready ✅
**Last Updated**: 2025-03-25
**Version**: 1.0
