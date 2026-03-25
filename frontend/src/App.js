import React from 'react';
import { 
  Container, 
  Typography, 
  Box
} from '@mui/material';
import SummaryCards from './SummaryCards';

// Simple Chat Component
const SimpleChat = () => {
  const [showChat, setShowChat] = React.useState(false);
  
  return (
    <>
      <div 
        style={{
          position: 'fixed',
          bottom: '20px',
          right: '20px',
          width: '50px',
          height: '50px',
          background: '#007bff',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          color: 'white',
          fontSize: '20px',
          boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
          zIndex: '9999'
        }}
        onClick={() => setShowChat(!showChat)}
      >
        💬
      </div>
      
      {showChat && (
        <div 
          style={{
            position: 'fixed',
            bottom: '80px',
            right: '20px',
            width: '300px',
            height: '400px',
            background: 'white',
            border: '1px solid #ccc',
            borderRadius: '8px',
            boxShadow: '0 8px 32px rgba(0,0,0,0.2)',
            zIndex: '10000'
          }}
        >
          <div style={{
            background: '#007bff',
            color: 'white',
            padding: '10px',
            borderRadius: '8px 8px 0 0',
            fontWeight: 'bold'
          }}>
            AI Chat
            <button 
              onClick={() => setShowChat(false)}
              style={{
                float: 'right',
                background: 'none',
                border: 'none',
                color: 'white',
                fontSize: '18px',
                cursor: 'pointer'
              }}
            >
              ×
            </button>
          </div>
          <div style={{ padding: '10px' }}>
            <p>Hello! Ask me anything about Swachh Bharat or garbage management.</p>
          </div>
        </div>
      )}
    </>
  );
};

const App = () => {
  return (
    <div style={{ position: 'relative', minHeight: '100vh' }}>
      {/* SIMPLE TEXT TEST - Should be visible */}
      <div style={{
        position: 'fixed',
        top: '20px',
        right: '20px',
        background: 'red',
        color: 'white',
        padding: '15px',
        zIndex: '999999',
        fontSize: '18px',
        fontWeight: 'bold'
      }}>
        CHAT TEST
      </div>
      
      {/* CHAT ICON */}
      <div 
        style={{
          position: 'fixed',
          bottom: '30px',
          right: '30px',
          width: '60px',
          height: '60px',
          background: '#007bff',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          color: 'white',
          fontSize: '24px',
          boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
          zIndex: '999999',
          border: '3px solid yellow'
        }}
      >
        💬
      </div>
      
      <Container maxWidth="lg" sx={{ py: 4 }}>
        <Typography variant="h3" component="h1" gutterBottom align="center" color="primary">
          Smart Garbage Detection System
        </Typography>

        {/* Summary Cards */}
        <SummaryCards />

        {/* Simple Info Section */}
        <Box sx={{ mt: 4, textAlign: 'center' }}>
          <Typography variant="h6" color="text.secondary">
            Garbage Detection & Monitoring System
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Real-time monitoring and management of garbage detection cases
          </Typography>
        </Box>
      </Container>
    </div>
  );
};

export default App;
