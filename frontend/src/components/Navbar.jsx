import React from 'react';
import { Home } from 'lucide-react';

export default function Navbar() {
  return (
    <nav className="navbar">
      <div style={{ width: '200px' }}></div>

      <div className="navbar-brand">VEITA</div>

      <div className="navbar-right">
        <button className="nav-icon-btn" title="Home">
          <Home size={18} />
        </button>
      </div>
    </nav>
  );
}
