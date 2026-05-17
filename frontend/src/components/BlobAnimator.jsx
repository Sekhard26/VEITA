import React from 'react';

export default function BlobAnimator({ status, isListening }) {
  return (
    <div className="hud-wrapper">
      <div className={`hud-container ${status}`}>
        
        {/* The futuristic core */}
        <div className={`hud-core-btn ${isListening ? 'active' : ''} ${status}`}>
          <div className="hud-core-glow"></div>
          <div className="core-speaking-anim">
             <div className="s-ring s-ring-1"></div>
             <div className="s-ring s-ring-2"></div>
             <div className="s-ring s-ring-3"></div>
             <div className="s-core"></div>
          </div>
        </div>

        {/* Futuristic Scanner Rings */}
        <div className="hud-ring ring-1"></div>
        <div className="hud-ring ring-2"></div>
        <div className="hud-ring ring-3"></div>
        
        {/* Data points */}
        <div className="hud-data-points">
           <span className="dp">SYS_READY</span>
           <span className="dp">{status.toUpperCase()}</span>
           <span className="dp">V_2.0</span>
        </div>
        
        {/* Dynamic audio waves (visible when speaking/listening) */}
        <div className="hud-waves">
           <div className="wave w1"></div>
           <div className="wave w2"></div>
           <div className="wave w3"></div>
           <div className="wave w4"></div>
           <div className="wave w5"></div>
        </div>
      </div>

      <p className="subtitle-text">
        {status === 'speaking'
          ? 'SYNTHESIZING AUDIO...'
          : status === 'listening'
          ? 'AWAITING VOCAL INPUT...'
          : 'VEITA SYSTEM ONLINE'}
      </p>
    </div>
  );
}
