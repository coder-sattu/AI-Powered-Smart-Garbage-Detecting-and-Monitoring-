-- PostgreSQL CREATE TABLE query for garbage_reports
-- Use this with existing Hackathon database

CREATE TABLE IF NOT EXISTS garbage_reports (
    id SERIAL PRIMARY KEY,
    location TEXT,
    email_subject TEXT,
    email_body TEXT,
    cleaning_days INTEGER,  -- Time in MINUTES
    status TEXT,           -- 'confirmed', 'rejected', 'pending'
    reply_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add index for faster queries
CREATE INDEX IF NOT EXISTS idx_garbage_reports_status ON garbage_reports(status);
CREATE INDEX IF NOT EXISTS idx_garbage_reports_reply_date ON garbage_reports(reply_date);

-- Insert default record with current 2-minute delay
INSERT INTO garbage_reports (location, email_subject, email_body, cleaning_days, status)
VALUES ('Rajaramnagar, Ishwarpur', 'System Default', 'Initial configuration', 2, 'confirmed')
ON CONFLICT DO NOTHING;
