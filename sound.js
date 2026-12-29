// Short, dry battlefield sounds: boots, hooves, wheels, steel, muskets, cannon. They live in sounds.json (made by tools/sound/make.py).
const VOL = 1.15;
export class Sound {
  constructor() { this.on = true; this.last = {}; this.live = 0; this.file = fetch('sounds.json').then(r => r.json()).catch(() => null); }
  /* must be called from a touch. Phones only let a page make noise after one, and go quiet again after a call or a locked screen */
  start() {
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return; this.session(); if (this.x) { if (this.x.state !== 'running') this.x.resume?.().catch?.(() => { }); this.hush?.play?.().catch(() => { }); return; }
    try { const x = this.x = new A({ latencyHint: 'interactive' }); const c = x.createDynamicsCompressor(); c.threshold.value = -7; c.knee.value = 6; c.ratio.value = 9; c.attack.value = .002; c.release.value = .12; this.out = x.createGain(); this.out.gain.value = this.on ? VOL : 0; this.out.connect(c); c.connect(x.destination); this.end_ = c; x.resume?.();
      const s = x.createBufferSource(); s.buffer = x.createBuffer(1, 1, 22050); s.connect(x.destination); s.start();
      this.file.then(async J => { if (!J) return; const b = atob(J.mp3), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); const B = await new Promise((r, j) => { const p = x.decodeAudioData(u.buffer, r, j); p?.then?.(r, j); }); /* a click at the start tells how much silence this phone's decoder added */ const d = B.getChannelData(0); let i = 0; while (i < d.length && Math.abs(d[i]) < .4) i++; this.off = i / B.sampleRate; this.at = J.at; this.buf = B; const w = this.want; this.want = null; if (w && performance.now() - w[2] < 1500) this.play(w[0], w[1]); }).catch(() => { });
    } catch { this.x = null; }
  }
  /* "playback" is what music and video apps use: it is heard even with the iPhone's silent switch on. Older iPhones need a silent track instead */
  session() { try { if (navigator.audioSession) navigator.audioSession.type = this.on ? 'playback' : 'auto'; else if (/iP(hone|ad|od)/.test(navigator.userAgent) && !this.hush) { const n = 8000, v = new DataView(new ArrayBuffer(44 + n)), t = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); }; t(0, 'RIFF'); v.setUint32(4, 36 + n, true); t(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); t(36, 'data'); v.setUint32(40, n, true); for (let i = 0; i < n; i++) v.setUint8(44 + i, 128); const a = this.hush = new Audio(URL.createObjectURL(new Blob([v.buffer], { type: 'audio/wav' }))); a.loop = true; a.setAttribute('playsinline', ''); if (this.on) a.play().catch(() => { this.hush = null; }); } } catch { } }
  mute(m) { this.on = !m; if (this.x) this.out.gain.setTargetAtTime(m ? 0 : VOL, this.x.currentTime, .03); if (m) this.hush?.pause(); this.session(); }
  sleep(h) { if (!this.x) return; if (h) { this.x.suspend().catch(() => { }); this.hush?.pause(); } else { this.x.resume().catch(() => { }); if (this.on) this.hush?.play?.().catch(() => { }); } }
  play(n, o = {}) {
    const x = this.x; if (!x || !this.on) return; if (!this.buf) { this.want = [n, o, performance.now()]; return; } const { v = 1, r = 1, wait = 0, far = 0, gap = .045 } = o, p = this.at[n], t = x.currentTime + wait; if (!p || v < .01 || this.live > 18 || t - (this.last[n] ?? -9) < gap) return; this.last[n] = t;
    const s = x.createBufferSource(), g = x.createGain(); s.buffer = this.buf; s.playbackRate.value = r * (.965 + Math.random() * .07); g.gain.value = v; let e = s; if (far) { const l = x.createBiquadFilter(); l.type = 'lowpass'; l.frequency.value = 1500; s.connect(l); e = l; } e.connect(g); g.connect(this.out); this.live++; s.onended = () => { this.live--; g.disconnect(); }; s.start(t, this.off + p[0], p[1]); this.log?.push(n);
  }
  /* what the game asks for */
  tap() { this.play('pick', { v: .8 }); }
  tick() { this.play('tick', { v: .6 }); }
  march() { this.play('boots'); }
  hoof() { this.play('gallop'); }
  wheels() { this.play('wheels'); }
  cloth(v = .9) { this.play('cloth', { v }); }
  wings() { this.play('wings'); }
  land(k = 1) { this.play('land', { v: k }); }
  drum() { this.play('drum'); }
  deep(v = 1) { this.play('deep', { v }); }
  steel() { this.play(Math.random() < .5 ? 'clash' : 'sword', { gap: .16 }); }
  cannon(v = 1) { this.play('cannon', { v, gap: .09 }); }
  hit(k = 1) { this.play('blast', { v: Math.min(1, .35 + k * .55), r: 1.15 - Math.min(.3, k * .2), gap: .10 }); }
  boom() { this.play('cannon', { v: 1, r: .82 }); this.play('blast', { v: .8, r: .85, wait: .05 }); }
  splinter(v = 1) { this.play('splinter', { v }); }
  thud(v = 1) { this.play('thud', { v }); }
  volley(v = 1) { this.play('volley', { v, gap: .3 }); }
  flame() { this.play('flame', { gap: .2 }); }
  roar() { this.play('roar', { gap: .3 }); }
  cheer(k = 1) { this.play('shout', { v: Math.min(1, .3 + k * .5), gap: .3 }); }
  horn(r = 1) { this.play('horn', { r, gap: .3 }); }
  alarm() { this.play('alarm', { gap: .4 }); }
  sour() { this.play('fall', { gap: .4 }); }
  win() { this.play('win'); }
  distant(n, v) { this.play(n, { v, far: 1, r: .9 + Math.random() * .15, gap: .12 }); }
}
