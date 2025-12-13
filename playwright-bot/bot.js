// bot.js - Autonomous Recorder with Dynamic Duration
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const WebSocket = require('ws');

// --- CONFIGURATION ---
// The bot will now read the duration from the command line.
// This is just a fallback in case it's not provided.
const FALLBACK_DURATION_MINUTES = 60; 

// process.argv[2] is the meet_url
// process.argv[3] will be our new duration argument
if (process.argv.length < 3) {
  console.error('Usage: node bot.js <meet_url> [duration_in_minutes]');
  process.exit(1);
}
const MEET_URL = process.argv[2];
// Use the provided duration, or the fallback if it's missing.
const meetingDurationMinutes = parseInt(process.argv[3], 10) || FALLBACK_DURATION_MINUTES;

const BACKEND_WS = process.env.BACKEND_WS || 'ws://localhost:8000/ws-audio';

(async () => {
  try {
    const userDataDir = path.join(__dirname, 'chrome-profile');
    const chromeExe = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
    console.log("Attempting to use custom Chrome profile and browser.");

    const launchOptions = {
      headless: false,
      executablePath: chromeExe,
      args: ['--use-fake-ui-for-media-stream', '--no-sandbox'],
    };

    const context = await chromium.launchPersistentContext(userDataDir, launchOptions);
    const page = await context.newPage();
    
    // ... (WebSocket, exposeFunction, and other setup remains the same) ...
    const ws = new WebSocket(BACKEND_WS);
    ws.on('open', () => console.log('Connected to backend WS.'));
    ws.on('close', () => console.log('WS closed.'));
    ws.on('error', (err) => console.error('WS error', err));
    
    await page.exposeFunction('onAudioChunk', (b64) => {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'audio_chunk', audio_b64: b64 }));
        }
    });

    console.log('Opening Meet URL:', MEET_URL);
    await page.goto(MEET_URL, { waitUntil: 'domcontentloaded', timeout: 60000 });

    try {
        const joinButton = await page.waitForSelector('button:has-text("Join now"), button:has-text("Join")', { timeout: 10000 });
        await joinButton.click();
        console.log('Auto-join successful.');
    } catch (e) {
      console.warn('Could not auto-join meeting. The bot may be waiting for host approval.');
    }
    
    // ... (Recorder injection logic remains the same) ...
    await page.evaluate(() => {
      (async () => {
        try {
          const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm;codecs=opus' });
          recorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
              const reader = new FileReader();
              reader.onload = () => { if (window.onAudioChunk) window.onAudioChunk(reader.result.split(',')[1]); };
              reader.readAsDataURL(event.data);
            }
          };
          recorder.start(3000);
          console.log('Audio recorder started.');
        } catch (err) { console.error('Failed to start recorder:', err); }
      })();
    });

    console.log(`Bot is running. Auto-shutdown in ${meetingDurationMinutes} minutes.`);
    
    // --- UPDATED: AUTO-SHUTDOWN LOGIC ---
    setTimeout(async () => {
      console.log(`Scheduled meeting duration of ${meetingDurationMinutes} minutes has ended. Shutting down bot.`);
      await context.close();
      ws.close();
      process.exit(0);
    }, meetingDurationMinutes * 60 * 1000); // Convert minutes to milliseconds

  } catch (err) {
    console.error('Fatal error in bot:', err);
    process.exit(1);
  }
})();

