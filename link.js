/* Sends gesture names from the headset to your computer through three free public message relays (any one is enough) (MQTT).
   Both sides use the same 6-letter code. Only gesture names are ever sent. */
window.GESTURES = {
  'thumbs-up': 'Thumbs up', 'thumbs-down': 'Thumbs down', 'peace': 'Peace sign', 'point': 'Pointing', 'fist': 'Fist',
  'open-hand': 'Open hand', 'ok': 'OK sign', 'rock-on': 'Rock on', 'call-me': 'Call me',
};
window.newCode = () => Array.from(crypto.getRandomValues(new Uint8Array(6)), n => 'ABCDEFGHJKMNPQRSTUVWXYZ'[n % 23]).join('');
window.cleanCode = s => String(s || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 6);
window.GestureLink = class {
  constructor(code, role, on = {}) {
    this.topic = 'hand-skeleton/v1/' + code; this.role = role; this.on = on; this.seen = []; this.pcAt = -1e9; this.up = 0;
    const urls = window.HS_RELAYS || ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt', 'wss://mqtt.eclipseprojects.io:443/mqtt'];
    this.clients = urls.map(u => {
      const c = mqtt.connect(u, { clientId: 'hs-' + crypto.randomUUID().slice(0, 18), reconnectPeriod: 4000, connectTimeout: 8000, clean: true });
      c.on('connect', () => { c.subscribe(this.topic + (role === 'computer' ? '/gesture' : '/computer')); this.hello(); this.changed(); });
      for (const e of ['close', 'offline']) c.on(e, () => this.changed());
      c.on('error', () => {}); c.on('message', (t, m) => this.got(t, m)); return c;
    });
    if (role === 'computer') this.beat = setInterval(() => this.hello(), 4000);
  }
  get online() { return this.clients.some(c => c.connected); }
  get computerHere() { return performance.now() - this.pcAt < 11000; }
  changed() { this.on.status?.(this.online); }
  put(where, o) { let n = 0; for (const c of this.clients) if (c.connected) { c.publish(this.topic + where, JSON.stringify(o)); n++; } return n > 0; }
  hello() { if (this.role === 'computer') this.put('/computer', { here: 1 }); }
  send(gesture, hand) { return this.put('/gesture', { id: crypto.randomUUID().slice(0, 8), gesture, hand }); }
  got(topic, raw) {
    if (topic.endsWith('/computer')) { const was = this.computerHere; this.pcAt = performance.now(); if (!was) this.changed(); return; }
    let m; try { m = JSON.parse(raw.toString()); } catch { return; }
    if (!Object.hasOwn(window.GESTURES, m.gesture) || this.seen.includes(m.id)) return;    // unknown, or another relay's copy
    this.seen.push(m.id); if (this.seen.length > 60) this.seen.shift(); this.on.gesture?.(m.gesture, m.hand === 'left' ? 'left' : 'right');
  }
  stop() { clearInterval(this.beat); for (const c of this.clients) c.end(true); }
};
