import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import L, { Icon } from 'leaflet';
import { MapContainer, TileLayer, Marker, } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import {
  Box,
  Typography,
  Paper,
  Card,
  CardMedia,
  CardContent,
  Divider,
  ToggleButton,
  ToggleButtonGroup,
  IconButton,
  Grid
} from '@mui/material';
import { LocationOn, Close, CameraAlt, Image as ImageIcon, Satellite, Map as MapIcon, ArrowBack } from '@mui/icons-material';

// Fix for default markers in react-leaflet
delete Icon.Default.prototype._getIconUrl;
Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

const MapsPage = () => {
  const navigate = useNavigate();
  const [userLocation, setUserLocation] = useState([28.6139, 77.2090]); // Default to New Delhi, India
  const [locationError, setLocationError] = useState('');
  const [mapLayer, setMapLayer] = useState('street'); // 'street' or 'satellite'
  const [locationFound, setLocationFound] = useState(false); // Track if location is found
  const [detectedImages, setDetectedImages] = useState([]); // Store detected garbage images
  const [locationName, setLocationName] = useState(''); // Store location name

  // Get user's actual location
  useEffect(() => {
    console.log('Getting user location...');
    
    // First, try to get browser location
    if (navigator.geolocation) {
      console.log('Geolocation supported, requesting position...');
      
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const lat = position.coords.latitude;
          const lng = position.coords.longitude;
          console.log('✅ SUCCESS - Location found:', lat, lng);
          console.log('Accuracy:', position.coords.accuracy, 'meters');
          setUserLocation([lat, lng]);
          setLocationFound(true); // Mark location as found
          setLocationError('');
          // Get location name from coordinates
          getLocationName(lat, lng);
        },
        (error) => {
          console.error('❌ ERROR - Location failed:', error);
          console.log('Error code:', error.code);
          console.log('Error message:', error.message);
          
          // Show detailed error info
          let errorMsg = '';
          switch(error.code) {
            case 1:
              errorMsg = 'PERMISSION_DENIED - You clicked "Block" or "Don\'t Allow"';
              break;
            case 2:
              errorMsg = 'POSITION_UNAVAILABLE - Network error or GPS issue';
              break;
            case 3:
              errorMsg = 'TIMEOUT - Location request took too long';
              break;
            default:
              errorMsg = 'UNKNOWN ERROR - ' + error.message;
          }
          
          setLocationError(`Location error: ${errorMsg}`);
        },
        {
          enableHighAccuracy: true,
          timeout: 15000,
          maximumAge: 0
        }
      );
    } else {
      console.error('❌ Geolocation not supported');
      setLocationError('Geolocation not supported by this browser.');
    }
    
    // Add manual location override for testing
    console.log('💡 TIP: If location keeps showing Delhi, your browser is blocking location access.');
    console.log('💡 Check the address bar for location permissions.');
    
  }, []);

  // Function to get location name from coordinates using reverse geocoding
  const getLocationName = async (lat, lng) => {
    try {
      // Using Nominatim API for reverse geocoding (free and open)
      const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}&zoom=18&addressdetails=1`);
      const data = await response.json();
      
      if (data && data.display_name) {
        // Extract meaningful location name
        const address = data.address;
        let locationText = '';
        
        if (address.suburb || address.neighbourhood) {
          locationText = `${address.suburb || address.neighbourhood}`;
        }
        if (address.city || address.town || address.village) {
          locationText += locationText ? `, ${address.city || address.town || address.village}` : `${address.city || address.town || address.village}`;
        }
        
        setLocationName(locationText || data.display_name.split(',')[0]);
      }
    } catch (error) {
      console.error('Error getting location name:', error);
      setLocationName('Unknown Location');
    }
  };

  // Fetch detected garbage images for open cases only
  useEffect(() => {
    const fetchOpenCaseImages = async () => {
      try {
        // Fetch open cases from the database
        const response = await fetch('/api/cases/open');
        
        if (response.ok) {
          const openCases = await response.json();
          
          // Extract image paths from open cases
          const imagesFromOpenCases = openCases
            .filter(case_ => case_.status === 'OPEN' && case_.image)
            .map(case_ => ({
              filename: case_.image,
              path: `/garbageimages/${case_.image}`,
              // Format date as "22, March 2025"
              date: new Date(case_.start_time).toLocaleDateString('en-US', {
                day: 'numeric',
                month: 'long',
                year: 'numeric'
              }).replace(',', ''),
              caseId: case_.id,
              location: locationName || 'Rajaramnagar, Ishwarpur'
            }));
          
          setDetectedImages(imagesFromOpenCases);
        } else {
          console.log('Backend not available, no images to display');
          setDetectedImages([]);
        }
      } catch (error) {
        console.error('Error fetching open case images:', error);
        setDetectedImages([]);
      }
    };

    fetchOpenCaseImages();
  }, [locationName]); // Re-fetch when location name changes

  // Show loading state until location is found
  if (!locationFound) {
    return (
      <Box sx={{ height: '100vh', width: '100%', p: 2, bgcolor: '#f5f5f5' }}>
        <Typography variant="h4" sx={{ mb: 3, textAlign: 'center', fontWeight: 'bold', color: '#1976d2' }}>
          🗺️ Garbage Detection Map
        </Typography>
        
        <Box sx={{ display: 'flex', gap: 2, height: 'calc(100vh - 120px)' }}>
          {/* Map Side with Black Border */}
          <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
            {/* Map Layer Toggle */}
            <Paper sx={{ p: 1, mb: 1, zIndex: 1000, position: 'relative', border: '3px solid black', borderRadius: 2 }}>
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
            </Paper>

            {locationError && (
              <Paper sx={{ p: 1, bgcolor: 'warning.main', color: 'white', borderRadius: 1, mb: 1 }}>
                <Typography variant="body2">{locationError}</Typography>
              </Paper>
            )}
            
            {/* Map Container with Black Border */}
            <Box sx={{ 
              flex: 1, 
              position: 'relative',
              border: '3px solid black',
              borderRadius: 2,
              overflow: 'hidden'
            }}>
              {!locationFound && (
                <Box sx={{ 
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  right: 0,
                  bottom: 0,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  bgcolor: 'rgba(255,255,255,255,0.9)',
                  zIndex: 1000
                }}>
                  <Paper sx={{ p: 4, border: '3px solid black', borderRadius: 2, textAlign: 'center' }}>
                    
                    <Typography variant="body2" color="text.secondary">
                      📍 Click "Allow" to see your current location on the map
                    </Typography>
                  </Paper>
                </Box>
              )}
            </Box>
          </Box>

          {/* Location Info Side with Black Border */}
        
        </Box>
      </Box>
    );
  }

  return (
    <Box sx={{ height: '100vh', width: '100%', p: 2, bgcolor: '#f5f5f5' }}>
      <Typography variant="h4" sx={{ mb: 3, textAlign: 'center', fontWeight: 'bold', color: '#1976d2' }}>
        🗺️ Garbage Detection Map
      </Typography>
      
      <Box sx={{ display: 'flex', gap: 2, height: 'calc(100vh - 120px)' }}>
        {/* Map Side with Black Border */}
        <Box sx={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          {/* Map Layer Toggle */}
          <Paper sx={{ p: 1, mb: 1, zIndex: 1000, position: 'relative', border: '3px solid black', borderRadius: 2 }}>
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
          </Paper>

          {locationError && (
            <Paper sx={{ p: 1, bgcolor: 'warning.main', color: 'white', borderRadius: 1, mb: 1 }}>
              <Typography variant="body2">{locationError}</Typography>
            </Paper>
          )}
          
          {/* Map Container with Black Border */}
          <Box sx={{ 
            flex: 1, 
            position: 'relative',
            border: '3px solid black',
            borderRadius: 2,
            overflow: 'hidden'
          }}>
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

              {/* User Location Marker - RED with Location Label */}
              <Marker
                position={userLocation}
                icon={L.divIcon({
                  html: `
                    <div style="
                      position: relative;
                      text-align: center;
                    ">
                      <div style="
                        color: #f44336;
                        font-weight: bold;
                        font-size: 14px;
                        margin-bottom: 8px;
                        white-space: nowrap;
                        text-shadow: 1px 1px 2px rgba(255,255,255,0.8);
                      ">${locationName || 'Rajaramnagar, Ishwarpur'}</div>
                      <div style="
                        background-color: #f44336;
                        width: 24px;
                        height: 24px;
                        border-radius: 50%;
                        border: 3px solid white;
                        box-shadow: 0 2px 8px rgba(0,0,0,0.4);
                        margin: 0 auto;
                      "></div>
                    </div>
                  `,
                  className: 'user-location-marker',
                  iconSize: [120, 40],
                  iconAnchor: [60, 40],
                })}
              />
            </MapContainer>
          </Box>
        </Box>

        {/* Detected Garbage Images Section */}
        <Box sx={{ width: 400, height: '100%', overflow: 'auto' }}>
          <Paper sx={{ 
            p: 2, 
            height: '100%',
            border: '3px solid black',
            borderRadius: 2
          }}>
            <Typography variant="h6" sx={{ mb: 2, display: 'flex', alignItems: 'center' }}>
              <CameraAlt sx={{ mr: 1 }} />
              Detected Garbage Images
            </Typography>
            <Divider sx={{ mb: 2 }} />
            
            {detectedImages.length > 0 ? (
              <Box sx={{ maxHeight: 'calc(100% - 100px)', overflowY: 'auto' }}>
                <Grid container spacing={1}>
                  {detectedImages.map((image, index) => (
                    <Grid item xs={6} sm={4} key={index}>
                      <Card sx={{ cursor: 'pointer', '&:hover': { boxShadow: 3 } }}>
                        <CardMedia
                          component="img"
                          height="80"
                          image={image.path}
                          alt={image.filename}
                          sx={{ objectFit: 'cover' }}
                        />
                        <CardContent sx={{ p: 1, '&:last-child': { pb: 1 } }}>
                          <Typography variant="caption" display="block" sx={{ fontWeight: 'bold' }}>
                            Garbage Detected #{image.caseId}
                          </Typography>
                          <Typography variant="caption" display="block">
                            📍 {image.location}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            📅 {image.date}
                          </Typography>
                        </CardContent>
                      </Card>
                    </Grid>
                  ))}
                </Grid>
              </Box>
            ) : (
              <Box sx={{ textAlign: 'center', py: 4 }}>
                <ImageIcon sx={{ fontSize: 48, color: '#999', mb: 1 }} />
                <Typography variant="body2" color="text.secondary">
                  No garbage images detected yet
                </Typography>
              </Box>
            )}
          </Paper>
        </Box>
      </Box>
    </Box>
  );
};

export default MapsPage;
