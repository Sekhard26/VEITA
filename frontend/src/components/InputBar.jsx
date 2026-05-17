import React, { useState } from 'react';
import { Send } from 'lucide-react';

export default function InputBar({ onSendCommand }) {
  const [text, setText] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim()) {
      onSendCommand(text.trim());
      setText('');
    }
  };

  return (
    <form className="input-container" onSubmit={handleSubmit}>
      <input
        type="text"
        className="input-field"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Type your command…"
      />
      <button type="submit" className="action-btn" disabled={!text.trim()}>
        <Send size={20} />
      </button>
    </form>
  );
}
