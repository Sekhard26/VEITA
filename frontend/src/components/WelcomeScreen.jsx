import React from 'react';

export default function WelcomeScreen({ isOnline, onGoOnline }) {
  return (
    <div className={`welcome-screen ${isOnline ? 'hidden' : ''}`}>
      <div className="cyber-grid"></div>
      
      <div className="welcome-rings w-ring-1"></div>
      <div className="welcome-rings w-ring-2"></div>
      <div className="welcome-rings w-ring-3"></div>
      
      <div className="welcome-content">
        <h1 className="welcome-title">VEITA</h1>
        <p className="welcome-subtitle">SYSTEM OFFLINE // AWAITING ACTIVATION</p>
        
        <button className="go-online-btn" onClick={onGoOnline}>
          GO ONLINE
        </button>
      </div>

      <div className="tech-decor top-left"></div>
      <div className="tech-decor top-right"></div>
      <div className="tech-decor bottom-left"></div>
      <div className="tech-decor bottom-right"></div>
    </div>
  );
}
