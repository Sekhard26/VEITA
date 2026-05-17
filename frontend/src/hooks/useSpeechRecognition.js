import { useState, useEffect, useRef, useCallback } from 'react';

export default function useSpeechRecognition(onSendCommand, status, setStatus, initialListen = true) {
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);
  const shouldListenRef = useRef(initialListen);   // master switch
  const restartTimerRef = useRef(null);
  const onSendRef = useRef(onSendCommand);
  const statusRef = useRef(status);

  useEffect(() => { onSendRef.current = onSendCommand; }, [onSendCommand]);
  useEffect(() => { statusRef.current = status; }, [status]);

  const startListening = useCallback(() => {
    if (!shouldListenRef.current) return;
    if (statusRef.current === 'speaking' || statusRef.current === 'shutting_down') return;
    try {
      recognitionRef.current?.start();
    } catch (e) {
      // Already started
    }
  }, []);

  const scheduleRestart = useCallback((delayMs = 300) => {
    clearTimeout(restartTimerRef.current);
    restartTimerRef.current = setTimeout(() => {
      if (shouldListenRef.current) {
        startListening();
      }
    }, delayMs);
  }, [startListening]);

  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      console.warn('SpeechRecognition not supported.');
      shouldListenRef.current = false;
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setIsListening(true);
      setStatus('listening');
    };

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      if (transcript.trim()) {
        onSendRef.current(transcript);
      }
    };

    recognition.onerror = (event) => {
      if (event.error !== 'no-speech' && event.error !== 'aborted') {
        console.error('Speech recognition error:', event.error);
      }
    };

    recognition.onend = () => {
      setIsListening(false);
      setStatus((prev) => (prev === 'listening' ? 'idle' : prev));
      scheduleRestart();
    };

    recognitionRef.current = recognition;
    startListening();

    return () => {
      shouldListenRef.current = false;
      clearTimeout(restartTimerRef.current);
      try { recognition.abort(); } catch (_) {}
    };
  }, [scheduleRestart, setStatus, startListening]);

  useEffect(() => {
    if (status === 'speaking') {
      try { recognitionRef.current?.abort(); } catch (_) {}
      clearTimeout(restartTimerRef.current);
    } else if (status === 'shutting_down') {
      shouldListenRef.current = false;
      try { recognitionRef.current?.abort(); } catch (_) {}
      clearTimeout(restartTimerRef.current);
      setIsListening(false);
    } else if (status === 'idle') {
      scheduleRestart(600);
    }
  }, [status, scheduleRestart]);

  const toggleMute = useCallback(() => {
    if (shouldListenRef.current) {
      shouldListenRef.current = false;
      clearTimeout(restartTimerRef.current);
      try { recognitionRef.current?.abort(); } catch (_) {}
      setIsListening(false);
      setStatus('idle');
    } else {
      shouldListenRef.current = true;
      startListening();
    }
  }, [setStatus, startListening]);

  return { isListening, toggleMute, shouldListenRef };
}
