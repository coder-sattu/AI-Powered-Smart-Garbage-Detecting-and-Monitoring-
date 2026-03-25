import React, { useState, useRef, useEffect } from 'react';
import './chatWidget.css';

const ChatWidget = () => {
  console.log('ChatWidget component rendering!'); // Debug log
  
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const toggleChat = () => setIsOpen(!isOpen);
  const closeChat = () => setIsOpen(false);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');
    setIsLoading(true);
    setMessages(prev => [...prev, { type: 'user', text: userMessage }]);

    try {
      const response = await fetch('/api/chatbot/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCookie('csrftoken'),
        },
        body: JSON.stringify({ query: userMessage })
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(prev => [...prev, { type: 'bot', text: data.answer || data.response }]);
      } else {
        setMessages(prev => [...prev, { type: 'bot', text: 'Sorry, I encountered an error.' }]);
      }
    } catch (error) {
      setMessages(prev => [...prev, { type: 'bot', text: 'Connection error. Please try again.' }]);
    } finally {
      setIsLoading(false);
    }
  };

  const getCookie = (name) => {
    let cookieValue = null;
    if (document.cookie) {
      const cookies = document.cookie.split(';');
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === (name + '=')) {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  };

  return (
    <>
      {/* DEBUG TEST ELEMENT - VERY VISIBLE */}
      <div style={{
        position: 'fixed',
        top: '10px',
        right: '10px',
        background: 'red',
        color: 'white',
        padding: '10px',
        zIndex: '99999',
        fontSize: '16px',
        fontWeight: 'bold'
      }}>
        CHAT WIDGET LOADED
      </div>
      
      {/* Chat Icon */}
      <div 
        className="chat-icon" 
        onClick={toggleChat} 
        title="Chat with AI"
        style={{
          position: 'fixed',
          bottom: '20px',
          right: '20px',
          width: '60px',
          height: '60px',
          background: 'red',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          color: 'white',
          fontSize: '24px',
          boxShadow: '0 4px 12px rgba(0, 0, 0, 0.5)',
          zIndex: '99999',
          border: '3px solid yellow'
        }}
      >
        💬
      </div>

      {/* Chat Popup */}
      {isOpen && (
        <div 
          className="chat-popup"
          style={{
            position: 'fixed',
            bottom: '80px',
            right: '20px',
            width: '300px',
            height: '400px',
            background: 'white',
            borderRadius: '8px',
            boxShadow: '0 8px 32px rgba(0, 0, 0, 0.15)',
            display: 'flex',
            flexDirection: 'column',
            zIndex: '10000',
            border: '1px solid #e2e8f0'
          }}
        >
          <div className="chat-header">
            <span>AI Assistant</span>
            <button className="close-btn" onClick={closeChat}>×</button>
          </div>
          
          <div className="chat-messages">
            {messages.length === 0 ? (
              <div className="welcome">Hello! How can I help you?</div>
            ) : (
              messages.map((msg, i) => (
                <div key={i} className={`message ${msg.type}`}>
                  {msg.text}
                </div>
              ))
            )}
            {isLoading && <div className="message bot">Typing...</div>}
            <div ref={messagesEndRef} />
          </div>
          
          <div className="chat-input">
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Type your message..."
              disabled={isLoading}
            />
            <button onClick={sendMessage} disabled={isLoading || !inputMessage.trim()}>
              Send
            </button>
          </div>
        </div>
      )}
    </>
  );
};

export default ChatWidget;
