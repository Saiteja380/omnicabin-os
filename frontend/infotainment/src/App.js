import React, { useState, useEffect, useRef } from 'react';
import { Car, Eye, ShieldCheck, Navigation, AlertTriangle, Gauge, Mic, Volume2, Zap } from 'lucide-react';
import './App.css';

const API = "http://localhost:8000/telemetry/live";

function App() {
  const [hasStarted, setHasStarted] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [availableVoices, setAvailableVoices] = useState([]);
  
  const [data, setData] = useState({
    vehicle_state: { speed_kmh: 0, rpm: 0, gear: 'P' },
    driver_state: { drowsy: false, eye_gap: "0.000" },
    geo_state: { landmark: null, fact: null },
    ambient_state: { hvac_temp: 22, lighting: "NORMAL" }
  });

  const prevAlert = useRef("NONE");
  const prevLandmark = useRef(null);

  // --- LOAD VOICES ---
  useEffect(() => {
    const loadVoices = () => setAvailableVoices(window.speechSynthesis.getVoices());
    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
  }, []);

  // --- VOICE SYNTHESIZER (FEMALE INDIAN ENGLISH FIX) ---
  const speak = (text, priority = false) => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      
      // 1. Get all Indian English voices
      const indianVoices = availableVoices.filter(v => v.lang === 'en-IN' || v.lang === 'en_IN');
      
      // 2. Hunt for specific Female names (Neerja for Windows, Veena for Mac) or the word 'female'
      let femaleVoice = indianVoices.find(v => 
        v.name.toLowerCase().includes('female') || 
        v.name.toLowerCase().includes('neerja') || 
        v.name.toLowerCase().includes('veena')
      );

      // 3. Fallback: If no explicit female tag is found, pick an Indian voice that IS NOT Ravi or Rishi (Male)
      if (!femaleVoice && indianVoices.length > 0) {
        femaleVoice = indianVoices.find(v => 
          !v.name.toLowerCase().includes('ravi') && 
          !v.name.toLowerCase().includes('rishi') &&
          !v.name.toLowerCase().includes('male')
        ) || indianVoices[0]; 
      }

      // 4. Apply the voice
      if (femaleVoice) {
        utterance.voice = femaleVoice;
      }

      utterance.rate = priority ? 1.05 : 0.9;
      utterance.pitch = priority ? 1.2 : 1.1; // Slightly higher pitch helps it sound more natural
      
      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => setIsSpeaking(false);
      window.speechSynthesis.speak(utterance);
    }
  };

  const handleIgnition = () => {
    setHasStarted(true);
    speak("Omni cabin O.S. initialized. Welcome aboard. Cabin climate set to 22 degrees.");
  };

  // --- DATA FETCHING ---
  useEffect(() => {
    if (!hasStarted) return;
    const timer = setInterval(async () => {
      try {
        const res = await fetch(API);
        setData(await res.json());
      } catch (e) { console.log("Reconnecting..."); }
    }, 500);
    return () => clearInterval(timer);
  }, [hasStarted]);

  const speed = data.vehicle_state.speed_kmh;
  const isDrowsy = data.driver_state.drowsy && speed > 10;
  const isSpeeding = speed > 120;
  const activeAlert = isDrowsy ? "EMERGENCY" : isSpeeding ? "WARNING" : "NONE";

  // --- TRIGGER VOICE PROACTIVELY ---
  useEffect(() => {
    if (!hasStarted) return;

    if (activeAlert !== prevAlert.current) {
      if (activeAlert === "EMERGENCY") {
        // FIX: Hardcoded to 16 degrees to bypass the API fetch race condition
        speak(`Critical Alert. Fatigue detected. Ambient Agent has engaged. HVAC dropped to 16 degrees to maintain driver alertness.`, true);
      } else if (activeAlert === "WARNING") {
        speak("Warning. You are exceeding the safe speed limit.", true);
      }
      prevAlert.current = activeAlert;
    }
    
    if (activeAlert === "NONE" && data.geo_state.landmark && data.geo_state.landmark !== prevLandmark.current) {
      speak(`Approaching ${data.geo_state.landmark}. ${data.geo_state.fact}`);
      prevLandmark.current = data.geo_state.landmark;
    }
  }, [activeAlert, data.geo_state.landmark, data.ambient_state.hvac_temp, hasStarted]);

  // --- RENDER STANDBY SCREEN ---
  if (!hasStarted) {
    return (
      <div className="app-container" style={{ justifyContent: 'center', alignItems: 'center' }}>
        <ShieldCheck size={80} color="#0f0" style={{ animation: 'logoPulse 2s infinite alternate' }} />
        <h1 style={{ fontSize: '3rem', letterSpacing: '4px', margin: '10px 0 0 0' }}>OMNICABIN OS</h1>
        <p style={{ color: '#555', letterSpacing: '2px', marginBottom: '40px' }}>SYSTEM STANDBY</p>
        <button className="ignition-btn" onClick={handleIgnition}>
          <Zap size={20} /> INITIATE IGNITION
        </button>
      </div>
    );
  }

  // --- RENDER DASHBOARD ---
  return (
    <div className={`app-container ${activeAlert === "EMERGENCY" ? 'alert-mode' : activeAlert === "WARNING" ? 'speed-mode' : 'normal-mode'}`}>
      <nav className="top-nav">
        <div className="nav-logo">
          <ShieldCheck size={28} color={activeAlert === "EMERGENCY" ? "#fff" : activeAlert === "WARNING" ? "#ff0" : "#0f0"} />
          <h2>OMNICABIN OS</h2>
        </div>
        
        <div className={`voice-indicator ${isSpeaking ? 'speaking' : ''}`}>
           {isSpeaking ? <Volume2 size={18} /> : <Mic size={18} />}
           <span>{isSpeaking ? "SYSTEM AUDIO: BROADCASTING" : "SYSTEM AUDIO: STANDBY"}</span>
        </div>

        <div className="nav-status">
            <span className={`api-badge ${activeAlert === "WARNING" ? 'warn' : ''}`}>SATELLITE LINK: ACTIVE</span>
        </div>
      </nav>

      <main className="dashboard-grid">
        {/* POWERTRAIN */}
        <div className={`glass-card ${activeAlert === "WARNING" ? 'glow-warn' : ''}`}>
          <div className="card-header"><Car size={18}/> Powertrain</div>
          <div className="val-box">
            <span className={`value ${activeAlert === "WARNING" ? 'text-warn' : ''}`}>{speed.toFixed(1)}</span>
            <span className="unit">km/h</span>
          </div>
          <div className="val-box">
            <span className="value">{data.vehicle_state.rpm}</span>
            <span className="unit">RPM</span>
          </div>
          <div className="gear-bg">{data.vehicle_state.gear}</div>
        </div>

        {/* NAVIGATION HUD */}
        <div className={`glass-card map-card ${activeAlert === "EMERGENCY" ? 'glow-danger' : activeAlert === "WARNING" ? 'glow-warn' : ''}`}>
          <div className="card-header" style={{position: 'absolute', top: '15px', left: '15px', zIndex: 10, background: 'rgba(0,0,0,0.8)', padding: '5px 10px', borderRadius: '5px'}}><Navigation size={18}/> Navigation: Los Santos</div>
          <div className="map-wrapper">
            <iframe src="https://gta-5-map.com?embed=light" title="Map" width="100%" height="100%" frameBorder="0" className="map-iframe"></iframe>
            
            {/* Top Slim Banners */}
            {activeAlert !== "NONE" && (
              <div className={`map-hud-banner ${activeAlert === "EMERGENCY" ? 'danger' : 'warning'}`}>
                {activeAlert === "EMERGENCY" ? <AlertTriangle size={18} /> : <Gauge size={18} />}
                <span>{activeAlert === "EMERGENCY" ? "FATIGUE OVERRIDE ACTIVE" : "OVERSPEED: REDUCE VELOCITY"}</span>
              </div>
            )}

            <div className={`car-pointer ${speed > 0 ? 'driving' : ''}`}>
              <Navigation size={36} fill={activeAlert === "WARNING" ? "#ff0" : "#0f0"} color={activeAlert === "WARNING" ? "#ff0" : "#0f0"} />
            </div>

            {/* Landmark Popup */}
            {!isDrowsy && data.geo_state.landmark && (
              <div className={`geo-popup ${activeAlert === "WARNING" ? 'pushed-up' : ''}`}>
                <div className="geo-name">📍 {data.geo_state.landmark}</div>
                <div className="geo-fact">{data.geo_state.fact}</div>
              </div>
            )}
          </div>
        </div>

        {/* BIOMETRICS & AMBIENT STATUS */}
        <div className="glass-card">
          <div className="card-header"><Eye size={18}/> Biometrics</div>
          <div className="val-box"><span className="label">EAR: </span><span className="value">{data.driver_state.eye_gap}</span></div>
          <div className="status-indicator" style={{marginBottom: '20px'}}>
            {activeAlert === "EMERGENCY" ? <span className="danger-txt">🚨 FATIGUE</span> : 
             activeAlert === "WARNING" ? <span className="warn-txt">⚠️ SPEEDING</span> : 
             <span className="safe-txt">🟢 FOCUSED</span>}
          </div>
          
          <div className="card-header" style={{marginTop: 'auto'}}><Zap size={18}/> Ambient Agent</div>
          <div className="val-box"><span className="label">HVAC: </span><span className={`value ${data.ambient_state.hvac_temp === 16 ? 'text-warn' : ''}`} style={{fontSize: '2rem'}}>{data.ambient_state.hvac_temp}°C</span></div>
        </div>
      </main>

      {/* Global Docked Alert */}
      {activeAlert !== "NONE" && (
        <div className={`global-hud-dock ${activeAlert === "EMERGENCY" ? 'red-hud' : 'yellow-hud'}`}>
           <div className="hud-content">
             <h1>{activeAlert === "EMERGENCY" ? "EMERGENCY ALERT" : "SPEED WARNING"}</h1>
             <p>{activeAlert === "EMERGENCY" ? "CABIN INTERVENTION ACTIVE - HVAC DROPPING" : "EXCEEDING SAFETY LIMIT (120 KM/H)"}</p>
           </div>
        </div>
      )}
    </div>
  );
}

export default App;