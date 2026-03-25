import React, { useState, useEffect } from 'react';
import { Grid, Card, CardContent, Box, Typography, CircularProgress, Dialog } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { AssignmentLate, Today, CheckCircle, Schedule, Assessment } from '@mui/icons-material';
import MapComponent from './MapComponent';

const SummaryCards = () => {
  const navigate = useNavigate();
  const [stats, setStats] = useState([
    { 
      title: 'Total Cases', 
      value: 0, 
      color: '#9C27B0', 
      icon: <Assessment />, 
      subtitle: 'All reported cases',
      
    },
    { 
      title: 'Open Cases', 
      value: 0, 
      color: '#FF9800', 
      icon: <AssignmentLate />, 
      subtitle: 'Currently pending cleanup',
      
    },
    { 
      title: 'New Cases Today', 
      value: 0, 
      color: '#2196F3', 
      icon: <Today />, 
      subtitle: 'Detected today',
    },
    { 
      title: 'Resolved Today', 
      value: 0, 
      color: '#4CAF50', 
      icon: <CheckCircle />, 
      subtitle: 'Cleaned up today',
    }
  ]);
  const [loading, setLoading] = useState(true);
  const [mapDialogOpen, setMapDialogOpen] = useState(false);

  useEffect(() => {
    fetchStatistics();
    const interval = setInterval(fetchStatistics, 30000); // Update every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const fetchStatistics = async () => {
    try {
      const response = await fetch('/api/statistics/');
      if (response.ok) {
        const data = await response.json();
        setStats([
          { 
            title: 'Total Cases', 
            value: data.total_cases || 0, 
            color: '#9C27B0', 
            icon: <Assessment />, 
            subtitle: 'All reported cases',
            
          },
          { 
            title: 'Open Cases', 
            value: data.open_cases, 
           color: '#F44336', 
            icon: <AssignmentLate />, 
            subtitle: 'Currently pending cleanup',
            
          },
          { 
            title: 'New Cases Today', 
            value: data.new_today, 
            color: '#2196F3', 
            icon: <Today />, 
            subtitle: 'Detected today',
            
          },
          { 
            title: 'Resolved Today', 
            value: data.resolved_today, 
            color: '#4CAF50', 
            icon: <CheckCircle />, 
            subtitle: 'Cleaned up today',
            
          }
        ]);
      }
    } catch (error) {
      console.error('Error fetching statistics:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', p: 4 }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <>
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {stats.map((stat, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <Card 
              sx={{ 
                bgcolor: '#ffffff',
                border: '1px solid #e0e0e0',
                borderRadius: 3,
                boxShadow: '0 2px 8px rgba(0, 0, 0, 0.1)',
                borderTop: `4px solid ${stat.color}`,
                transition: 'transform 0.2s, box-shadow 0.2s',
                cursor: stat.title === 'Open Cases' ? 'pointer' : 'default',
                '&:hover': {
                  transform: stat.title === 'Open Cases' ? 'translateY(-2px)' : 'none',
                  boxShadow: stat.title === 'Open Cases' ? '0 4px 16px rgba(0, 0, 0, 0.15)' : '0 2px 8px rgba(0, 0, 0, 0.1)'
                }
              }}
              onClick={() => stat.title === 'Open Cases' && navigate('/maps')}
            >
              <CardContent sx={{ p: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Box sx={{ color: stat.color, mr: 1 }}>
                    {stat.icon}
                  </Box>
                  <Box sx={{ flex: 1 }}>
                    <Typography variant="body2" sx={{ color: '#666666', fontSize: '0.875rem', fontWeight: 500 }}>
                      {stat.title}
                    </Typography>
                    <Typography variant="caption" sx={{ color: '#999999' }}>
                      {stat.subtitle}
                    </Typography>
                  </Box>
                </Box>
                <Typography 
                  variant="h4" 
                  sx={{ 
                    color: '#333333',
                    fontWeight: 'bold',
                    mb: 1
                  }}
                >
                  {stat.value}
                </Typography>
                <Typography variant="caption" sx={{ color: '#666666', fontSize: '0.75rem', lineHeight: 1.3 }}>
                  {stat.description}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Map Dialog for Open Cases */}
      <Dialog
        open={mapDialogOpen}
        onClose={() => setMapDialogOpen(false)}
        maxWidth="xl"
        fullWidth
        PaperProps={{
          sx: {
            height: '90vh',
            maxHeight: '90vh'
          }
        }}
      >
        <MapComponent />
      </Dialog>
    </>
  );
};

export default SummaryCards;
