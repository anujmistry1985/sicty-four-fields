// The sounds of a war seen from a mountain: feet, iron, horns, wind and a few crows, with a slow score under it. They live in sounds.json (made by tools/sound/make.py).
const VOL = 1.15;
export class Sound {
  constructor() { this.on = true; this.music = true; this.last = {}; this.live = 0; this.file = fetch('sounds.json').then(r => r.json()).catch(() => null); }
  /* must be called from a touch. Phones only let a page make noise after one, and go quiet again after a call or a locked screen */
  start() {
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return; this.session(); if (this.x) { if (this.x.state !== 'running') this.x.resume?.().catch?.(() => { }); this.hush?.play?.().catch(() => { }); return; }
    try { const x = this.x = new A({ latencyHint: 'interactive' }); const c = x.createDynamicsCompressor(); c.threshold.value = -7; c.knee.value = 6; c.ratio.value = 9; c.attack.value = .002; c.release.value = .12; this.out = x.createGain(); this.out.gain.value = this.on ? VOL : 0; this.out.connect(c); c.connect(x.destination); this.end_ = c; x.resume?.(); this.score();
      const s = x.createBufferSource(); s.buffer = x.createBuffer(1, 1, 22050); s.connect(x.destination); s.start();
      this.file.then(async J => { if (!J) return; const b = atob(J.mp3), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); const B = await new Promise((r, j) => { const p = x.decodeAudioData(u.buffer, r, j); p?.then?.(r, j); }); /* a click at the start tells how much silence this phone's decoder added */ const d = B.getChannelData(0); let i = 0; while (i < d.length && Math.abs(d[i]) < .4) i++; this.off = i / B.sampleRate; this.at = J.at; this.buf = B; this.fire(); const w = this.want; this.want = null; if (w && performance.now() - w[2] < 1500) this.play(w[0], w[1]); }).catch(() => { });
    } catch { this.x = null; }
  }
  /* "playback" is what music and video apps use: it is heard even with the iPhone's silent switch on. Older iPhones need a silent track instead */
  session() { try { if (navigator.audioSession) navigator.audioSession.type = this.on ? 'playback' : 'auto'; else if (/iP(hone|ad|od)/.test(navigator.userAgent) && !this.hush) { const n = 8000, v = new DataView(new ArrayBuffer(44 + n)), t = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); }; t(0, 'RIFF'); v.setUint32(4, 36 + n, true); t(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, 8000, true); v.setUint32(28, 8000, true); v.setUint16(32, 1, true); v.setUint16(34, 8, true); t(36, 'data'); v.setUint32(40, n, true); for (let i = 0; i < n; i++) v.setUint8(44 + i, 128); const a = this.hush = new Audio(URL.createObjectURL(new Blob([v.buffer], { type: 'audio/wav' }))); a.loop = true; a.setAttribute('playsinline', ''); if (this.on) a.play().catch(() => { this.hush = null; }); } } catch { } }
  mute(m) { this.on = !m; if (this.x) this.out.gain.setTargetAtTime(m ? 0 : VOL, this.x.currentTime, .03); if (m) this.hush?.pause(); else { this.fire(); this.score(); } this.session(); }
  sleep(h) { if (!this.x) return; if (h) { this.x.suspend().catch(() => { }); this.hush?.pause(); } else { this.x.resume().catch(() => { }); if (this.on) this.hush?.play?.().catch(() => { }); } }
  play(n, o = {}) {
    const x = this.x; if (!x || !this.on) return; if (!this.buf) { this.want = [n, o, performance.now()]; return; } const { v = 1, r = 1, wait = 0, far = 0, gap = .045 } = o, p = this.at[n], t = x.currentTime + wait; if (!p || v < .01 || this.live > 18 || t - (this.last[n] ?? -9) < gap) return; this.last[n] = t;
    const s = x.createBufferSource(), g = x.createGain(); s.buffer = this.buf; s.playbackRate.value = r * (.985 + Math.random() * .03); g.gain.value = v; let e = s; if (far) { const l = x.createBiquadFilter(); l.type = 'lowpass'; l.frequency.value = 1500; s.connect(l); e = l; } e.connect(g); g.connect(this.out); this.live++; s.onended = () => { this.live--; g.disconnect(); }; s.start(t, this.off + p[0], p[1]); this.log?.push(n);
  }
  /* the score: fetched once the game has been touched, and looped without a seam */
  async score() { if (this.mus || !this.x || !this.music || !this.on) return; const x = this.x, g = this.mus = x.createGain(); g.gain.value = 0; g.connect(this.out); try { const J = await fetch('score.json').then(r => r.json()), b = atob(J.mp3), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); const B = await new Promise((r, j) => { const p = x.decodeAudioData(u.buffer, r, j); p?.then?.(r, j); }), s = this.tune = x.createBufferSource(); s.buffer = B; s.loop = true; s.loopStart = J.pre; s.loopEnd = J.pre + J.len; s.connect(g); s.start(0, J.pre); g.gain.setValueAtTime(0, x.currentTime); g.gain.linearRampToValueAtTime(this.music ? .30 : 0, x.currentTime + 5); } catch { this.mus = null; } }
  tunes(on) { this.music = on; if (on && !this.mus) this.score(); else if (this.mus) this.mus.gain.setTargetAtTime(on ? .30 : 0, this.x.currentTime, .4); }
  /* the wind and the crows, looped */
  fire() { if (this.bed || !this.buf || !this.on) return; const x = this.x, [t, d] = this.at.outdoors, s = this.bed = x.createBufferSource(), g = x.createGain(); s.buffer = this.buf; s.loop = true; s.loopStart = this.off + t; s.loopEnd = this.off + t + d - .01; g.gain.value = 0; g.gain.linearRampToValueAtTime(.8, x.currentTime + 3); s.connect(g); g.connect(this.out); s.start(0, s.loopStart); }
  /* what the game asks for */
  bell() { this.play('bell', { gap: 1 }); }
  tap() { this.play('pick'); }
  pick_() { this.play('pick'); }
  tick() { this.play('tick', { gap: .07 }); }
  land(k = 1) { this.play('foot', { v: k }); }
  tock() { this.play('steel', { v: .8 }); }
  /* footsteps for as long as the walk takes */
  march(d = .6, r = 1) { const n = Math.max(1, Math.round(d / .23)); for (let i = 0; i < n; i++) this.play('tramp', { wait: i * d / n + .03, v: .85 + .15 * (i % 2), r: r * (i % 2 ? .94 : 1.04), gap: .02 }); }
  heavy(d = .8) { const n = Math.max(1, Math.round(d / .26)); for (let i = 0; i < n; i++) this.play('stomp', { wait: i * d / n + .05, v: .7 + .2 * (i % 2), r: i % 2 ? .92 : 1.02, gap: .02 }); }
  splash(v = .6) { this.play('splash', { v, r: .9 + Math.random() * .2, gap: .12 }); }
  /* many at once */
  battle(d = 1) { const n = Math.ceil(d / .34); for (let i = 0; i < n; i++) { this.play('melee', { wait: i * .30, v: .8 + Math.random() * .3, r: .9 + Math.random() * .25, gap: .02 }); } }
  arrows() { this.play('arrows', { r: .92 + Math.random() * .16, gap: .1 }); }
  cheer(v = 1) { this.play('cheer', { v, r: .92 + Math.random() * .12, gap: .5 }); }
  trumpet() { this.play('trumpet', { gap: .5 }); }
  clash() { this.play('clash'); }
  gone() { this.play('gone', { gap: .2 }); }
  fall_() { this.play('fall'); }
  thud(v = 1) { this.play('thud', { v }); }
  hoof(d = .8) { this.play('trot'); if (d > .7) this.play('trot', { wait: .42, r: 1.06, gap: .02 }); }
  cloth(v = 1) { this.play('sail', { v }); }
  wings() { this.play('beat'); }
  flame() { this.play('breath', { gap: .2 }); }
  steel() { this.play('steel'); }
  drum() { this.play('toms', { gap: .4 }); }
  deep(v = 1) { this.play('tom', { v, gap: .3 }); }
  alarm() { this.play('check', { gap: .4 }); }
  sour() { this.play('sad', { gap: .4 }); }
  win() { this.play('win'); }
  good() { this.play('good'); }
}
