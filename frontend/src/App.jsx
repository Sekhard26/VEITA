import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';
import Navbar from './components/Navbar';
import BlobAnimator from './components/BlobAnimator';
import Console from './components/Console';
import InputBar from './components/InputBar';
import useSpeechRecognition from './hooks/useSpeechRecognition';
import WelcomeScreen from './components/WelcomeScreen';
import './index.css';

// Establish connection to the local Python backend core
const socket = io('http://localhost:5000');


function App() {
  const [status, setStatus] = useState('idle');
  const [messages, setMessages] = useState([]);
  const [isOnline, setIsOnline] = useState(false);

  // Helper to cleanly append message history to the interactive console dashboard
  const addMessage = (text, sender) => {
    setMessages(prev => [...prev, { id: Date.now() + Math.random(), text, sender }]);
  };

  // ── Socket Event Listener (Visual & Dashboard State Only) ──
  useEffect(() => {
    const handleStatusUpdate = (data) => {
      // 1. Instantly update the visual blob animations and mic lock states
      setStatus(data.status);

      // 2. Append text responses to the readable display console if provided
      if (data.text) {
        addMessage(data.text, 'veita');
      }
    };

    socket.on('veita_status', handleStatusUpdate);

    return () => {
      socket.off('veita_status', handleStatusUpdate);
    };
  }, []);

  // Broadcast typed or vocal inputs back to the Python processing thread
  const handleSendCommand = (cmd) => {
    addMessage(cmd, 'user');
    socket.emit('user_command', { command: cmd });
  };

  // Custom interface hook managing Web Speech Recognition / Microphone state locks
  // Starts disabled initially (initialListen=false)
  const { isListening, toggleMute, shouldListenRef } = useSpeechRecognition(
    handleSendCommand, 
    status, 
    setStatus,
    false
  );

  const handleGoOnline = () => {
    setIsOnline(true);
    
    // 1. Trigger the backend greeting
    setTimeout(() => {
      socket.emit('user_command', { command: 'hello' });
    }, 1000);

    // 2. Turn on the microphone safely AFTER she finishes speaking
    // 7000ms (7 seconds) guarantees she has finished saying "Good morning..."
    setTimeout(() => {
      if (!shouldListenRef.current) {
        toggleMute();
      }
    }, 7000);
  };

  return (
    <>
      <WelcomeScreen isOnline={isOnline} onGoOnline={handleGoOnline} />
      
      <div className={`main-app-container ${isOnline ? 'visible' : ''}`}>
        <Navbar />
        <div className="main-content">
          <BlobAnimator 
             status={status} 
             isListening={isListening} 
          />
          <Console messages={messages} />
          <InputBar onSendCommand={handleSendCommand} />
        </div>
      </div>
    </>
  );
}

export default App;