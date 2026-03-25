-- Create cameras table for dynamic map functionality
CREATE TABLE IF NOT EXISTS cameras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    description TEXT,
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample camera locations (you can update these with real coordinates)
INSERT INTO cameras (name, latitude, longitude, description) VALUES
('Main Entrance', 40.7128, -74.0060, 'Main building entrance camera'),
('Parking Lot A', 40.7135, -74.0055, 'Parking lot A surveillance'),
('Back Alley', 40.7120, -74.0065, 'Back alley monitoring camera'),
('Food Court', 40.7130, -74.0050, 'Food court area camera'),
('Emergency Exit', 40.7125, -74.0062, 'Emergency exit camera');
