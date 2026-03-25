import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import { Icon, divIcon } from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {
  Box,
  Typography,
  Chip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Grid,
  Card,
  CardMedia,
  CardContent,
  IconButton,
  Paper,
  Divider,
  ToggleButton,
  ToggleButtonGroup
} from '@mui/material';
import { LocationOn, Close, CameraAlt, Image as ImageIcon, Satellite, Map as MapIcon } from '@mui/icons-material';

// Fix for default markers in react-leaflet
delete Icon.Default.prototype._getIconUrl;
Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const MapComponent = () => {
  const [cameras, setCameras] = useState([]);
  const [userLocation, setUserLocation] = useState([28.6139, 77.2090]); // Default to New Delhi, India
  const [locationError, setLocationError] = useState('');
  const [locationCases, setLocationCases] = useState([]); // Add missing state
  const [selectedLocation, setSelectedLocation] = useState(null); // Add missing state
  const [dialogOpen, setDialogOpen] = useState(false); // Add missing state
  const [loading, setLoading] = useState(false); // No loading needed for just location
  const [mapLayer, setMapLayer] = useState('street'); // 'street' or 'satellite'
  const [detectionLogs, setDetectionLogs] = useState([]); // Detection logs from API

  // Get user's actual location
  useEffect(() => {
    console.log('=== GEOLOCATION START ===');
    
    if (navigator.geolocation) {
      console.log('Geolocation supported, requesting position...');
      
      // Try to get high-accuracy location
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;
          console.log('✅ SUCCESS - Got user location:', latitude, longitude);
          console.log('Accuracy:', position.coords.accuracy, 'meters');
          console.log('Setting user location to:', [latitude, longitude]);
          setUserLocation([latitude, longitude]);
          setLocationError('');
          
          // Show success notification
          alert(`📍 Location found!\nLat: ${latitude.toFixed(6)}\nLng: ${longitude.toFixed(6)}\nAccuracy: ${position.coords.accuracy?.toFixed(0)}m`);
        },
        (error) => {
          console.error('❌ ERROR - Geolocation failed:', error);
          console.log('Error code:', error.code);
          console.log('Error message:', error.message);
          
          let errorMessage = '';
          switch(error.code) {
            case error.PERMISSION_DENIED:
              errorMessage = "Location access denied. Please allow location access in your browser.";
              break;
            case error.POSITION_UNAVAILABLE:
              errorMessage = "Location information unavailable.";
              break;
            case error.TIMEOUT:
              errorMessage = "Location request timed out.";
              break;
            default:
              errorMessage = "Unknown error occurred.";
              break;
          }
          
          console.log('Setting error message:', errorMessage);
          setLocationError(errorMessage);
          alert(`🚫 ${errorMessage}\n\nUsing Delhi as fallback location.`);
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 0
        }
      );
    } else {
      console.log('❌ Geolocation NOT supported');
      setLocationError('Geolocation is not supported by your browser. Using New Delhi as default.');
      alert('❌ Geolocation not supported by your browser.\n\nUsing Delhi as fallback location.');
    }
    
    console.log('=== GEOLOCATION END ===');
  }, []);

  useEffect(() => {
    const fetchAllData = async () => {
      await Promise.all([fetchCameras(), fetchDetectionLogs()]);
    };
    fetchAllData();
    const interval = setInterval(fetchAllData, 30000); // Update every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchDetectionLogs = async () => {
    try {
      const response = await fetch('/api/locations');
      if (response.ok) {
        const data = await response.json();
        setDetectionLogs(data);
      }
    } catch (error) {
      console.error('Error fetching detection logs:', error);
    }
  };

  const fetchCameras = async () => {
    try {
      const response = await fetch('/api/cameras');
      if (response.ok) {
        const data = await response.json();
        setCameras(data.cameras || []);
      }
    } catch (error) {
      console.error('Error fetching cameras:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchLocationCases = async (location) => {
    try {
      const response = await fetch(`/api/cases/${encodeURIComponent(location)}`);
      if (response.ok) {
        const data = await response.json();
        setLocationCases(data.cases || []);
      }
    } catch (error) {
      console.error('Error fetching location cases:', error);
    }
  };

  const handleMarkerClick = (camera) => {
    fetchLocationCases(camera.name);
  };

  const getMarkerColor = (activeCases) => {
    if (activeCases > 0) return '#f44336'; // Red for active cases
    return '#4caf50'; // Green for clean
  };

  const createCustomIcon = (activeCases) => {
    const color = getMarkerColor(activeCases);
    return divIcon({
      html: `
        <div style="
          background-color: ${color};
          width: 30px;
          height: 30px;
          border-radius: 50%;
          border: 3px solid white;
          box-shadow: 0 2px 6px rgba(0,0,0,0.3);
          display: flex;
          align-items: center;
          justify-content: center;
        ">
          <CameraAlt style="color: white; font-size: 16px;" />
        </div>
      `,
      className: 'custom-marker',
      iconSize: [30, 30],
      iconAnchor: [15, 15],
    });
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
        <Typography>Loading map...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ height: '500px', width: '100%', position: 'relative', display: 'flex', gap: 2 }}>
      {/* Map Side */}
      <Box sx={{ flex: 1, height: '100%', display: 'flex', flexDirection: 'column' }}>
        {/* Map Layer Toggle */}
        <Box sx={{ p: 1, bgcolor: 'white', borderRadius: 1, mb: 1, zIndex: 1000, position: 'relative' }}>
          <ToggleButtonGroup
            value={mapLayer}
            exclusive
            onChange={(_, newLayer) => setMapLayer(newLayer)}
            size="small"
            sx={{ bgcolor: 'white' }}
          >
            <ToggleButton value="street" sx={{ px: 2, py: 1 }}>
              <MapIcon sx={{ mr: 1 }} />
              Street
            </ToggleButton>
            <ToggleButton value="satellite" sx={{ px: 2, py: 1 }}>
              <Satellite sx={{ mr: 1 }} />
              Satellite
            </ToggleButton>
          </ToggleButtonGroup>
        </Box>

        {locationError && (
          <Box sx={{ p: 1, bgcolor: 'warning.main', color: 'white', borderRadius: 1, mb: 1 }}>
            <Typography variant="body2">{locationError}</Typography>
          </Box>
        )}
        
        <Box sx={{ flex: 1, position: 'relative' }}>
          <MapContainer
            center={userLocation}
            zoom={16}
            style={{ height: '100%', width: '100%' }}
            zoomControl={true}
            attributionControl={true}
          >
            {/* OpenStreetMap Layer */}
            {mapLayer === 'street' && (
              <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                maxZoom={19}
                minZoom={1}
              />
            )}
            
            {/* Satellite Layer */}
            {mapLayer === 'satellite' && (
              <TileLayer
                url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                attribution='&copy; <a href="https://www.esri.com/">Esri</a> &copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                maxZoom={19}
                minZoom={1}
              />
            )}
            
            {/* User Location Marker */}
            <Marker
              position={userLocation}
              icon={divIcon({
                html: `
                  <div style="
                    background-color: #2196F3;
                    width: 20px;
                    height: 20px;
                    border-radius: 50%;
                    border: 3px solid white;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.3);
                  "></div>
                `,
                className: 'user-location-marker',
                iconSize: [20, 20],
                iconAnchor: [10, 10],
              })}
            >
              <Popup>
                <Box sx={{ p: 1 }}>
                  <Typography variant="subtitle2">Your Location</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Lat: {userLocation[0].toFixed(4)}, Lng: {userLocation[1].toFixed(4)}
                  </Typography>
                </Box>
              </Popup>
            </Marker>
            
            {cameras.map((camera) => (
              <Marker
                key={camera.id}
                position={[camera.latitude, camera.longitude]}
                icon={createCustomIcon(camera.active_cases)}
                eventHandlers={{
                  click: () => handleMarkerClick(camera),
                }}
              >
                <Popup>
                  <Box sx={{ p: 1 }}>
                    <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
                      {camera.name}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {camera.description}
                    </Typography>
                    <Chip
                      size="small"
                      label={`${camera.active_cases} active cases`}
                      color={camera.active_cases > 0 ? 'error' : 'success'}
                      sx={{ mt: 1 }}
                    />
                  </Box>
                </Popup>
              </Marker>
            ))}
            
            {/* Detection Log Markers - NEW ADDITION */}
            {detectionLogs.map((log) => (
              <Marker
                key={`log-${log.id}`}
                position={[log.lat, log.lng]}
                icon={L.divIcon({
                  html: `
                    <div style="
                      background-color: #ff5722;
                      width: 16px;
                      height: 16px;
                      border-radius: 50%;
                      border: 2px solid white;
                      box-shadow: 0 2px 4px rgba(0,0,0,0.3);
                      display: flex;
                      align-items: center;
                      justify-content: center;
                    ">
                      <span style="color: white; font-size: 10px; font-weight: bold;">!</span>
                    </div>
                  `,
                  className: 'detection-marker',
                  iconSize: [16, 16],
                  iconAnchor: [8, 8],
                })}
              >
                <Popup>
                  <Box sx={{ p: 1, minWidth: 200 }}>
                    <Typography variant="subtitle2" sx={{ fontWeight: 'bold', color: '#ff5722' }}>
                      🗑️ Garbage Detection
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Location: {log.location || 'Unknown'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Confidence: {(log.confidence * 100).toFixed(1)}%
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {new Date(log.timestamp).toLocaleString()}
                    </Typography>
                    {log.image_url && (
                      <Box sx={{ mt: 1 }}>
                        <img 
                          src={log.image_url} 
                          alt="Detection" 
                          style={{ width: '100%', maxHeight: '100px', objectFit: 'cover', borderRadius: 4 }}
                        />
                      </Box>
                    )}
                  </Box>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </Box>
      </Box>

      {/* Images Side */}
      <Box sx={{ width: 400, height: '100%', overflow: 'auto' }}>
        <Paper sx={{ p: 2, height: '100%' }}>
          <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center' }}>
            <ImageIcon sx={{ mr: 1 }} />
            Detected Garbage Images
          </Typography>
          <Divider sx={{ mb: 2 }} />
          
          {locationCases.filter(case_ => case_.image && case_.status === 'OPEN').length > 0 ? (
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
              {locationCases
                .filter(case_ => case_.image && case_.status === 'OPEN')
                .map((case_) => (
                  <Card key={case_.id} sx={{ maxWidth: '100%' }}>
                    <CardMedia
                      component="img"
                      height="120"
                      image={`/${case_.image}`}
                      alt={`Case ${case_.id}`}
                      sx={{ objectFit: 'cover' }}
                    />
                    <CardContent sx={{ p: 1 }}>
                      <Typography variant="caption" display="block">
                        Case ID: {case_.id}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Location: {case_.location}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {new Date(case_.start_time).toLocaleString()}
                      </Typography>
                    </CardContent>
                  </Card>
                ))}
            </Box>
          ) : (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <ImageIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
              <Typography variant="body2" color="text.secondary">
                No active garbage detections
              </Typography>
              <Typography variant="caption" color="text.secondary">
                Click on camera markers to see detections for specific locations
              </Typography>
            </Box>
          )}
        </Paper>
      </Box>

      {/* Location Details Dialog */}
      <Dialog
        open={dialogOpen}
        onClose={() => setDialogOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <LocationOn sx={{ mr: 1 }} />
              <Typography variant="h6">
                {selectedLocation?.name}
              </Typography>
            </Box>
            <IconButton onClick={() => setDialogOpen(false)}>
              <Close />
            </IconButton>
          </Box>
        </DialogTitle>
        <DialogContent>
          {selectedLocation && (
            <Box>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
                {selectedLocation.description}
              </Typography>
              <Typography variant="subtitle1" sx={{ mb: 2 }}>
                Recent Garbage Detection Images
              </Typography>
              <Grid container spacing={2}>
                {locationCases
                  .filter(case_ => case_.image && case_.status === 'OPEN')
                  .slice(0, 6)
                  .map((case_) => (
                    <Grid item xs={12} sm={6} md={4} key={case_.id}>
                      <Card>
                        <CardMedia
                          component="img"
                          height="150"
                          image={`/${case_.image}`}
                          alt={`Case ${case_.id}`}
                          sx={{ objectFit: 'cover' }}
                        />
                        <CardContent sx={{ p: 1 }}>
                          <Typography variant="caption" display="block">
                            Case ID: {case_.id}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            {new Date(case_.start_time).toLocaleString()}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
              </Grid>
              {locationCases.filter(case_ => case_.image && case_.status === 'OPEN').length === 0 && (
                <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', py: 4 }}>
                  No active garbage detections at this location
                </Typography>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Close</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default MapComponent;
