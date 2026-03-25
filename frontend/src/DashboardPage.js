import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Container, 
  Typography, 
  Box, 
  Paper, 
  Alert,
  CircularProgress,
  Button,
  Grid,
  AppBar,
  Toolbar,
  IconButton,
  Avatar,
  Menu,
  MenuItem,
  Tooltip,
  Badge,
  Drawer,
  List,
  ListItem,
  Divider
} from '@mui/material';
import { Camera, VideocamOff, Refresh, Logout, Menu as MenuIcon, Notifications } from '@mui/icons-material';
import SummaryCards from './SummaryCards';
import RAGChatWidget from './components/RAGChatWidget';

const DashboardPage = () => {
  const [isDetecting, setIsDetecting] = useState(true); // Always detecting
  const [detectionStatus, setDetectionStatus] = useState('active');
  const [detectionCount, setDetectionCount] = useState(0);
  const [outputImage, setOutputImage] = useState(null);
  const [error, setError] = useState('');
  const [dbAction, setDbAction] = useState('none');
  const [openCaseId, setOpenCaseId] = useState(null);
  const [cameraStarted, setCameraStarted] = useState(false);
  
  // State to persist last detection
  const [lastDetectionImage, setLastDetectionImage] = useState(null);
  const [lastDetectionCount, setLastDetectionCount] = useState(0);
  const [lastDetectionTime, setLastDetectionTime] = useState(null);
  const [hasActiveDetection, setHasActiveDetection] = useState(false);

  const videoRef = useRef(null);
  
  // Navbar state
  const [mobileOpen, setMobileOpen] = useState(false);
  const [anchorEl, setAnchorEl] = useState(null);
  const [notificationAnchorEl, setNotificationAnchorEl] = useState(null);
  const open = Boolean(anchorEl);
  const notificationOpen = Boolean(notificationAnchorEl);
  const [notifications, setNotifications] = useState([]);
  
  const navigate = useNavigate();

  useEffect(() => {
    // Check if user is logged in
    const isLoggedIn = localStorage.getItem('isLoggedIn');
    if (!isLoggedIn) {
      navigate('/login');
      return;
    }
    
    startCamera();

    // Start continuous CCTV detection automatically
    console.log("Starting continuous CCTV detection...");
    simulateCCTVDetection();

    return () => {
      if (videoRef.current && videoRef.current.srcObject) {
        const tracks = videoRef.current.srcObject.getTracks();
        tracks.forEach((track) => track.stop());
      }
    };
  }, [navigate]);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: true,
        audio: false
      });

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setCameraStarted(true);
      }
    } catch (err) {
      console.error('Camera start error:', err);
      setError('Unable to access camera.');
    }
  };

  const simulateCCTVDetection = async () => {
    if (!isDetecting || !videoRef.current) return;

    try {
      // Capture frame from video
      const canvas = document.createElement('canvas');
      const video = videoRef.current;
      
      if (video.videoWidth === 0 || video.videoHeight === 0) {
        console.log("Video not ready yet");
        setTimeout(simulateCCTVDetection, 1000);
        return;
      }

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0);

      const image = canvas.toDataURL("image/jpeg");
      
      if (!image || image === "data:,") {
        console.log("Invalid image data");
        setTimeout(simulateCCTVDetection, 1000);
        return;
      }

      setDetectionStatus('detecting');

      // Send to backend for real detection
      const response = await fetch('/api/detect/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ image: image })
      });

      if (!response.ok) {
        throw new Error(`Detection failed: ${response.status}`);
      }

      const data = await response.json();
      
      setDetectionCount(data.detection_count || 0);
      
      if (data.status === 'garbage' && data.detection_count > 0) {
        // New garbage detected - update the persistent detection
        const detectionImage = data.image ? "data:image/jpeg;base64," + data.image : null;
        
        setOutputImage(detectionImage);
        setLastDetectionImage(detectionImage);
        setLastDetectionCount(data.detection_count);
        setLastDetectionTime(new Date());
        setHasActiveDetection(true);
        setDbAction(data.db_action || 'detected');
        setOpenCaseId(data.open_case_id);
        
        console.log(`Detected ${data.detection_count} garbage items`);
        
        // Add notification
        const newNotification = {
          id: Date.now(),
          message: `Garbage detected! ${data.detection_count} objects found. Case ID: ${data.open_case_id || 'N/A'}`
        };
        setNotifications(prev => [newNotification, ...prev].slice(0, 10));
      } else {
        // No garbage detected - keep last detection if exists
        setDbAction(data.db_action || 'none');
        setOpenCaseId(null);
        
        // Keep the last detection image instead of clearing it
        if (hasActiveDetection) {
          setOutputImage(lastDetectionImage);
        } else {
          setOutputImage(null);
        }
      }

      // Continue detection loop
      if (isDetecting) {
        setTimeout(simulateCCTVDetection, 2000);
      }
    } catch (err) {
      console.error('Detection error:', err);
     
      setDetectionStatus('error');
      
      // Retry after delay
      if (isDetecting) {
        setTimeout(simulateCCTVDetection, 5000);
      }
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('isLoggedIn');
    localStorage.removeItem('userEmail');
    navigate('/login');
  };

  // Navbar handlers
  const handleClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handleClose = () => {
    setAnchorEl(null);
  };

  const handleNotificationClick = (event) => {
    setNotificationAnchorEl(event.currentTarget);
  };

  const handleNotificationClose = () => {
    setNotificationAnchorEl(null);
  };

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const drawerContent = (
    <Box sx={{ p: 2, width: 250 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', mt: 7 }}>
        <Tooltip title="Notifications" arrow>
          <IconButton
            onClick={handleNotificationClick}
            sx={{ backgroundColor: '#f1f5f9', mr: 1 }}
          >
            <Badge
              badgeContent={notifications.length}
              color="error"
              sx={{
                '& .MuiBadge-badge': {
                  fontSize: '0.6rem',
                  height: 16,
                  minWidth: 16,
                  padding: '0 4px',
                  top: 4,
                  right: 4
                }
              }}
            >
              <Notifications sx={{ color: '#22c55e', width: 20, height: 20 }} />
            </Badge>
          </IconButton>
        </Tooltip>
        <Typography variant="body2" sx={{ fontWeight: 500, cursor: 'pointer' }} onClick={handleNotificationClick}>
          Notifications
        </Typography>
      </Box>

      <Box sx={{ display: 'flex', alignItems: 'center', mt: 2 }}>
        <IconButton onClick={handleClick} disableRipple>
          <Avatar
            sx={{
              width: 33,
              height: 33,
              bgcolor: '#E4E8FF'
            }}
          />
        </IconButton>
        <Typography variant="body2" sx={{ ml: 1, fontWeight: 500 }}>
          Hello User
        </Typography>
      </Box>
    </Box>
  );

  return (
    <>
      <AppBar
        position="sticky"
        color="transparent"
        elevation={0}
        sx={{
          top: 0,
          background: 'linear-gradient(135deg, #f8fffe 0%, #f5f3ff 100%)',
          zIndex: (theme) => theme.zIndex.drawer + 1,
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
          px: { xs: 1, sm: 2 },
          backgroundColor: '#fff',
          height: { xs: 56, sm: 64, md: 70 },
          minHeight: { xs: 56, sm: 64, md: 70 },
        }}
      >
        <Toolbar
          sx={{
            display: 'flex',
            flexDirection: { xs: 'row', sm: 'row' },
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'nowrap',
            gap: 1
          }}
        >
          {/* Left: Logo */}
          <Box sx={{ display: 'flex', alignItems: 'center', flexDirection: 'column' }}>
            <Typography
              sx={{
                fontSize: '1.4rem',
                fontWeight: 700,
                letterSpacing: '0.5px',
                color: '#22c55e',
                lineHeight: 1.1,
                mb: 0,
              }}
            >
              Swachh Vision
            </Typography>
            <Typography
              variant="caption"
              sx={{
                color: '#64748B',
                fontSize: '0.65rem',
                fontWeight: 500,
                letterSpacing: '0.3px',
                display: 'block',
                lineHeight: 1.1,
                ml: 0,
                mr:4,
              }}
            >
              Clean. Detect. Report.
            </Typography>
          </Box>

          {/* Right: Notifications and Profile (Hidden on small screens) */}
          <Box sx={{ display: { xs: 'none', sm: 'flex' }, alignItems: 'center', ml: 'auto' }}>
            <Tooltip title="Notifications" arrow>
              <IconButton
                onClick={handleNotificationClick}
                sx={{
                  ml: 2,
                  backgroundColor: '#f1f5f9',
                  '&:hover': { backgroundColor: '#e2e8f0' }
                }}
                disableRipple
              >
                <Badge
                  badgeContent={notifications.length}
                  color="error"
                  sx={{
                    '& .MuiBadge-badge': {
                      fontSize: '0.6rem',
                      height: 16,
                      minWidth: 16,
                      padding: '0 4px',
                      top: 4,
                      right: 4
                    }
                  }}
                >
                  <Notifications sx={{ color: '#22c55e' }} />
                </Badge>
              </IconButton>
            </Tooltip>

            <IconButton onClick={handleClick} sx={{ ml: 2 }} disableRipple>
              <Avatar
                sx={{
                  width: 33,
                  height: 33,
                  bgcolor: '#E4E8FF'
                }}
              />
            </IconButton>

            <Menu
              anchorEl={anchorEl}
              open={open}
              onClose={handleClose}
              anchorOrigin={{
                vertical: 'bottom',
                horizontal: 'left',
              }}
              transformOrigin={{
                vertical: 'top',
                horizontal: 'left',
              }}
              PaperProps={{
                sx: {
                  minWidth: 120,
                  width: '220px',
                }
              }}
            >
              <MenuItem onClick={handleLogout}>
                Logout
              </MenuItem>
            </Menu>

            <Typography variant="body2" sx={{ ml: 1, fontWeight: 500 }}>
              Hello User
            </Typography>
          </Box>

          {/* Hamburger Icon (Only on Mobile) */}
          <Box sx={{ display: { xs: 'flex', sm: 'none' } }}>
            <IconButton onClick={handleDrawerToggle}>
              <MenuIcon />
            </IconButton>
          </Box>
        </Toolbar>
      </AppBar>

      {/* Mobile Drawer */}
      <Drawer
        anchor="right"
        open={mobileOpen}
        onClose={handleDrawerToggle}
        ModalProps={{ keepMounted: true }}
      >
        {drawerContent}
      </Drawer>

      {/* Notification Menu */}
      <Menu
        anchorEl={notificationAnchorEl}
        open={notificationOpen}
        onClose={handleNotificationClose}
        onClick={handleNotificationClose}
        PaperProps={{
          elevation: 3,
          sx: {
            width: 400,
            maxWidth: '100%',
            mt: 1.5,
            borderRadius: 2,
            boxShadow: '0 4px 20px rgba(0, 0, 0, 0.12)'
          }
        }}
        transformOrigin={{ horizontal: 'right', vertical: 'top' }}
        anchorOrigin={{ horizontal: 'right', vertical: 'bottom' }}
      >
        <Box
          sx={{
            px: 2,
            py: 1.5,
            borderBottom: "1px solid",
            borderColor: "divider",
            backgroundColor: "grey.50"
          }}
        >
          <Typography variant="subtitle1" fontWeight={600}>
            Notifications
          </Typography>
        </Box>

        <Box sx={{ maxHeight: 350, overflowY: "auto" }}>
          {notifications.length > 0 ? (
            <List disablePadding>
              {notifications.map((notification) => (
                <Box key={notification.id}>
                  <ListItem
                    sx={{
                      alignItems: "flex-start",
                      cursor: "pointer",
                      transition: "all 0.2s ease",
                      "&:hover": {
                        backgroundColor: "action.hover"
                      },
                      px: 2,
                      py: 1.5
                    }}
                  >
                    <Box>
                      <Typography
                        variant="subtitle2"
                        fontWeight={600}
                        sx={{ mb: 0.5 }}
                      >
                        System Notifications
                      </Typography>
                      <Typography
                        variant="body2"
                        color="text.secondary"
                      >
                        {notification.message}
                      </Typography>
                    </Box>
                  </ListItem>
                  <Divider />
                </Box>
              ))}
            </List>
          ) : (
            <Box
              sx={{
                py: 4,
                textAlign: "center",
                color: "text.secondary"
              }}
            >
              <Typography variant="body2">
                No new notifications
              </Typography>
            </Box>
          )}
        </Box>
      </Menu>

      <Container maxWidth="lg" sx={{ py: 3 }}>
        <SummaryCards />

        <Grid container spacing={3} sx={{ mt: 2 }}>
          <Grid item xs={12} md={8}>
            <Paper elevation={3} sx={{ p: 3, bgcolor: '#f9f9f9' }}>
              <Typography variant="h5" gutterBottom>
                Live Detection Feed
              </Typography>
              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}

              <Box sx={{ position: 'relative', bgcolor: '#000', borderRadius: 1, overflow: 'hidden' }}>
                <Box
                  sx={{
                    width: '100%',
                    height: 300,
                    bgcolor: '#1a1a1a',
                    position: 'relative',
                    overflow: 'hidden'
                  }}
                >
                  <Box
                    sx={{
                      position: 'absolute',
                      top: 12,
                      left: 16,
                      zIndex: 2
                    }}
                  >
                    <Typography variant="h6" sx={{ color: '#363636', fontWeight: 600 }}>
                      📹 CCTV Feed 
                    </Typography>
                  </Box>

                  <video
                    ref={videoRef}
                    autoPlay
                    playsInline
                    muted
                    style={{
                      width: '100%',
                      height: '100%',
                      objectFit: 'cover',
                      display: cameraStarted ? 'block' : 'none'
                    }}
                  />

                  {!cameraStarted && (
                    <Box
                      sx={{
                        width: '100%',
                        height: '100%',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        flexDirection: 'column',
                        color: '#fff'
                      }}
                    >
                      <CircularProgress size={30} sx={{ color: '#22c55e', mb: 2 }} />
                      <Typography variant="body2">Starting camera...</Typography>
                    </Box>
                  )}

                  <Box
                    sx={{
                      position: 'absolute',
                      top: 10,
                      right: 10,
                      display: 'flex',
                      alignItems: 'center',
                      gap: 1,
                      bgcolor: 'rgba(0,0,0,0.7)',
                      px: 2,
                      py: 1,
                      borderRadius: 1
                    }}
                  >
                    <Box
                      sx={{
                        width: 8,
                        height: 8,
                        borderRadius: '50%',
                        bgcolor: '#ff0000',
                        animation: 'pulse 2s infinite'
                      }}
                    />
                    <Typography variant="caption" sx={{ color: '#fff' }}>
                      LIVE
                    </Typography>
                  </Box>
                </Box>
              </Box>
            </Paper>
          </Grid>

          <Grid item xs={12} md={4}>
            <Paper elevation={3} sx={{ p: 3, bgcolor: '#f5f5f5' }}>
              <Typography variant="h5" gutterBottom>
                Detection Output
              </Typography>

              {outputImage && (
                <Box sx={{ mb: 2 }}>
                  <img
                    src={outputImage}
                    alt="Detection result"
                    style={{ width: '100%', height: 'auto', borderRadius: 1 }}
                  />
                  {hasActiveDetection && lastDetectionTime && (
                    <Typography variant="caption" sx={{ mt: 1, display: 'block', color: '#666' }}>
                      Last detected: {lastDetectionTime.toLocaleTimeString()}
                    </Typography>
                  )}
                </Box>
              )}

              {!outputImage && (
                <Box sx={{ 
                  bgcolor: '#fff', 
                  p: 4, 
                  borderRadius: 1, 
                  textAlign: 'center',
                  border: '2px dashed #ddd'
                }}>
                  <Typography variant="h6" sx={{ color: '#666', mb: 1 }}>
                    🗑️ No Garbage Detected
                  </Typography>
                  <Typography variant="body2" sx={{ color: '#999' }}>
                    Camera is monitoring for garbage...
                  </Typography>
                </Box>
              )}

              {outputImage && (
                <Box sx={{ bgcolor: '#fff', p: 2, borderRadius: 1 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Detection Status
                  </Typography>
                  
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2">Status:</Typography>
                    <Typography variant="body2" fontWeight="bold" color="success.main">
                      Garbage Detected ({lastDetectionCount} objects)
                    </Typography>
                  </Box>
                  
                  {hasActiveDetection && !openCaseId && (
                    <Typography variant="caption" sx={{ mt: 1, display: 'block', color: '#666' }}>
                      Showing last detection - monitoring for new garbage...
                    </Typography>
                  )}
                </Box>
              )}

            </Paper>
          </Grid>
        </Grid>
      </Container>
      
      {/* RAG CHAT WIDGET */}
      <RAGChatWidget />
    </>
  );
};

export default DashboardPage;