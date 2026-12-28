// Two phones, one secret word. Moves travel through free public message relays, locked with a key made from the word, so a relay sees only noise.
// Several relays are used at once and both phones keep the war, so losing one relay does not lose the game.
export const RELAYS = ['wss://broker.emqx.io:8084/mqtt', 'wss://broker.hivemq.com:8884/mqtt', 'wss://mqtt.eclipseprojects.io:443/mqtt', 'wss://test.mosquitto.org:8081/mqtt'];
const relays = () => window.RELAYS || RELAYS, enc = new TextEncoder(), dec = new TextDecoder(), KEY = 'sixtyfour.net', DEV = 'sixtyfour.device', cat = (...l) => { const o = new Uint8Array(l.reduce((s, a) => s + a.length, 0)); let i = 0; for (const a of l) { o.set(a, i); i += a.length; } return o; }, str = s => { const b = enc.encode(s); return cat([b.length >> 8, b.length & 255], b); }, hex = b => Array.from(b, x => x.toString(16).padStart(2, '0')).join(''), rand = n => crypto.getRandomValues(new Uint8Array(n)), sleep = ms => new Promise(r => setTimeout(r, ms));
/* one relay, speaking just enough MQTT 3.1.1 */
class Link {
  constructor(url, topic, onmsg, onup, onchange) { Object.assign(this, { url, topic, onmsg, onup, onchange, up: false, tries: 0, dead: false, q: -1 }); this.open(); }
  open() {
    if (this.dead) return; clearTimeout(this.rt); let w; try { w = this.w = new WebSocket(this.url, 'mqtt'); } catch { return this.again(); } w.binaryType = 'arraybuffer'; this.buf = new Uint8Array(0); const late = setTimeout(() => w.close(), 9000);
    w.onopen = () => this.send(0x10, cat(str('MQTT'), [4, 2, 0, 60], str('sf' + Array.from(rand(10), b => (b % 36).toString(36)).join(''))));
    w.onmessage = e => { if (w !== this.w) return; this.heard = Date.now(); this.buf = cat(this.buf, new Uint8Array(e.data)); for (; ;) { const b = this.buf; let n = 0, i = 1, m = 1; for (; ;) { if (i >= b.length) return; n += (b[i] & 127) * m; m *= 128; if (!(b[i++] & 128)) break; if (i > 5) return w.close(); } if (n > 100000) return w.close(); if (b.length < i + n) return; const p = b.subarray(i, i + n), t = b[0] >> 4; this.buf = b.slice(i + n);
        if (t === 2) { if (p[1]) return w.close(); clearTimeout(late); this.ask(); this.up = true; this.tries = 0; this.onup(this); } else if (t === 3) { const l = p[0] << 8 | p[1], k = dec.decode(p.subarray(2, 2 + l)).slice(this.topic.length + 1); this.onmsg(this, k, p.slice(2 + l + (b[0] >> 1 & 3 ? 2 : 0))); } } };
    w.onclose = w.onerror = () => { clearTimeout(late); if (w !== this.w) return; this.up = false; this.w = null; this.again(); }; clearInterval(this.pt); this.pt = setInterval(() => { if (!this.up) return; if (Date.now() - this.heard > 50000) return this.w && this.w.close(); this.send(0xc0, []); }, 20000);
  }
  ask() { this.send(0x82, cat([0, 1], str(this.topic + '/+'), [0])); }
  again() { if (!this.dead) { clearTimeout(this.rt); this.rt = setTimeout(() => this.open(), Math.min(20000, 900 * 1.7 ** this.tries++)); } this.onchange(); }
  send(h, b) { const l = []; let n = b.length; do { const d = n % 128; n = n >> 7; l.push(n ? d | 128 : d); } while (n); try { if (this.w && this.w.readyState === 1) this.w.send(cat([h], l, b)); } catch { } }
  pub(k, d, keep) { if (this.up) this.send(0x30 | (keep ? 1 : 0), cat(str(this.topic + '/' + k), d)); }
  wake() { if (!this.up) { this.tries = 0; const w = this.w; this.w = null; if (w) try { w.close(); } catch { } this.open(); } else this.send(0xc0, []); }
  end() { this.dead = true; clearTimeout(this.rt); clearInterval(this.pt); const w = this.w; this.w = null; this.up = false; if (w) try { w.close(); } catch { } }
}
const WORDS = 'amber anchor arrow autumn banner barley basil beacon birch bramble bronze canyon cedar cider cinder clover cobalt comet copper cricket crystal dagger delta dune ember falcon fern flint forest galley garnet ginger glacier granite harbor hazel heron honey indigo ivory jasper juniper kestrel lagoon lantern laurel linen lotus magnet maple marble meadow mint monsoon nectar nutmeg oasis olive onyx orchid osprey otter pepper pigeon plum poppy quartz quill raven reef ribbon river saddle saffron sage sparrow spruce summit thistle thunder timber topaz tulip velvet violet walnut willow winter zephyr'.split(' ');
export const pickWord = () => Array.from(crypto.getRandomValues(new Uint16Array(3)), v => WORDS[v % WORDS.length]).join(' '), norm = w => String(w || '').normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
const name = s => String(s || '').replace(/\s+/g, ' ').trim().slice(0, 16);
export class Net {
  /* cb: legal(moves) says whether a list of moves is a real game; play(cur, kept) takes a newer war; seen() when anything about the friend changes */
  constructor(cb) { this.cb = cb; this.on = false; this.links = []; document.addEventListener('visibilitychange', () => { if (!document.hidden) for (const l of this.links) l.wake(); }); addEventListener('online', () => this.links.forEach(l => l.wake())); }
  id() { let i; try { i = localStorage.getItem(DEV); } catch { } i = /^[0-9a-f]{16}$/.test(i || '') ? i : this._id || (this._id = hex(rand(8))); try { localStorage.setItem(DEV, i); } catch { } return i; }
  get side() { return this.cur.white === this.me ? 1 : -1; }
  get friend() { return this.names[1 - this.me] || 'Your friend'; }
  get up() { return this.links.some(l => l.up); }
  get here() { return Date.now() - this.seen < 30000; }
  tidy(o) { if (!o || typeof o.g !== 'string' || !Array.isArray(o.moves) || o.moves.length > 700 || !(o.white === 0 || o.white === 1)) return null; const c = { g: o.g.slice(0, 20), n: Math.floor(+o.n) || 0, moves: o.moves.map(m => +m | 0), land: Math.min(2, Math.max(0, +o.land | 0)), white: o.white, over: o.over && (o.over.w === 0 || o.over.w === 1) ? { w: o.over.w } : null, at: +o.at || 0 }; return this.cb.legal(c.moves) ? c : null; }
  static q(c) { return c ? c.n * 2000 + c.moves.length * 2 + (c.over ? 1 : 0) : -1; }
  stored() { try { const o = JSON.parse(localStorage.getItem(KEY)); if (!o || !(o.me === 0 || o.me === 1) || norm(o.word).length < 6) return null; const cur = this.tidy(o.cur); return cur && { word: String(o.word), me: o.me, cur, names: [name(o.names?.[0]), name(o.names?.[1])] }; } catch { return null; } }
  keep() { try { localStorage.setItem(KEY, JSON.stringify({ word: this.word, me: this.me, cur: this.cur, names: this.names })); } catch { } }
  forget() { try { localStorage.removeItem(KEY); } catch { } }
  async start(word) {
    this.stop(); const run = this.run = {}; this.word = word; const k = await crypto.subtle.importKey('raw', enc.encode(norm(word)), 'PBKDF2', false, ['deriveBits']), b = new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode('sixty-four-fields/1'), iterations: 200000 }, k, 384)); if (run !== this.run) return false; this.key = await crypto.subtle.importKey('raw', b.slice(0, 32), 'AES-GCM', false, ['encrypt', 'decrypt']); if (run !== this.run) return false;
    const topic = 'sixty-four-fields/' + hex(b.slice(32)); this.on = true; this.cur = null; this.me = -1; this.names = ['', '']; this.seats = [null, null]; this.seen = 0; this.box = { s: null, p0: {}, p1: {} }; this.links = relays().map(u => new Link(u, topic, (l, t, d) => this.hear(l, t, d, run), l => { l.q = -1; this.cb.seen(); setTimeout(() => this.heal(l), 1800); }, () => this.cb.seen())); clearInterval(this.ht); this.ht = setInterval(() => this.hello(), 12000); return true;
  }
  stop() { this.run = null; this.on = false; for (const l of this.links) l.end(); this.links = []; clearInterval(this.ht); }
  async lock(o) { const iv = rand(12); return cat(iv, new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, this.key, enc.encode(JSON.stringify(o))))); }
  async hear(l, t, d, run) {
    if (d.length < 30 || run !== this.run) return; let o; try { o = JSON.parse(dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: d.slice(0, 12) }, this.key, d.slice(12)))); } catch { return; } if (run !== this.run || !o) return;
    if (t === 's') { const c = this.tidy(o); if (!c) return; l.q = Math.max(l.q, Net.q(c)); if (!this.cur) { const b = this.box.s; if (!b || (c.g === b.g ? Net.q(c) > Net.q(b) : c.at > b.at)) this.box.s = c; return; } if (this.fits(c)) { this.cur = c; this.last = null; this.keep(); this.cb.play(c); } }
    else if (t === 'p0' || t === 'p1') { const i = +t[1], p = { id: String(o.id).slice(0, 20), name: name(o.name), g: String(o.g) }; if (!this.cur) { this.box[t][p.g] = p; return; } if (p.g !== this.cur.g) return; const was = this.names[i]; this.seats[i] = p; this.names[i] = p.name; if (i === this.me) { this.catching = p.id !== this.id(); if (this.catching) this.cb.elsewhere?.(); } else { this.keep(); if (!was) this.cb.joined?.(p.name); } this.cb.seen(); }
    else if (t === 'h') { if (!this.cur || o.id === this.id() || o.g !== this.cur.g) return; const was = this.here; this.seen = Date.now(); if (!was) { this.cb.seen(); this.hello(); } }
  }
  /* a newer war is only believed if it carries on from the one we know */
  fits(c) { const a = this.cur; if (c.g !== a.g || Net.q(c) <= Net.q(a)) return false; if (c.n > a.n) return this.done(a) && c.white === ((c.n - a.n) % 2 ? 1 - a.white : a.white); if (c.white !== a.white || c.land !== a.land || a.over) return false; if (!a.moves.every((m, i) => c.moves[i] === m)) return false; /* they may add their own move, never ours */ const mine = c.moves.length > a.moves.length && ((a.moves.length % 2 === 0) === (a.white === this.me)); return !mine || !!this.catching; }
  done(a) { return !!a.over || this.cb.finished(a.moves); }
  async hello() { if (!this.on || this.me < 0 || !this.cur) return; const d = await this.lock({ id: this.id(), g: this.cur.g }); for (const l of this.links) l.pub('h', d); }
  async sit(i, nm) { this.me = i; this.names[i] = nm; this.seats[i] = { id: this.id(), name: nm, g: this.cur.g }; const d = await this.lock(this.seats[i]); for (const l of this.links) l.pub('p' + i, d, 1); }
  /* a relay that has fallen behind, or forgotten the war, is brought up to date by whichever phone knows more */
  async heal(l) { if (!this.on || !l.up || !this.cur || this.me < 0) return; if (l.q < Net.q(this.cur)) l.pub('s', await this.lock(this.cur), 1); if (this.seats[this.me]) l.pub('p' + this.me, await this.lock(this.seats[this.me]), 1); this.hello(); }
  async push(ch) { if (!this.on || !this.cur) return; this.cur = { ...this.cur, ...ch, at: Date.now() }; const run = this.run, q = Net.q(this.cur); this.keep(); const d = await this.lock(this.cur); if (run !== this.run) return; for (const l of this.links) l.pub('s', d, 1); /* a relay that never echoes it back is reconnected, and healed */ setTimeout(() => { if (run === this.run) for (const l of this.links) if (l.up && l.q < q) l.w?.close(); }, 9000); }
  async until(f, ms) { const e = Date.now() + ms, run = this.run; while (!f() && Date.now() < e && run === this.run) await sleep(100); return run === this.run && f(); }
  async reach(word, say) { if (norm(word).length < 6) { say('Use at least six letters, so nobody else picks the same word.'); return false; } say('Connecting…'); if (!await this.start(word)) return false; const run = this.run; if (await this.until(() => this.up, 12000)) return true; if (run === this.run) { this.stop(); say('Could not reach the internet relays. Check your connection and try again.'); } return false; }
  async gather(ms) { await this.until(() => this.box.s, ms); if (this.box.s) await sleep(1200); return this.box.s; }
  async host(word, nm, land, say) {
    if (!await this.reach(word, say)) return false; const run = this.run, o = await this.gather(2600); if (run !== this.run) return false; if (o && !this.done(o) && Date.now() - o.at < 12096e5) { const own = this.box.p0[o.g]?.id === this.id(); this.stop(); say(own ? 'You already have a war under this word. Tap Join to return to it, or pick a new word.' : 'Someone is already using that word. Pick another.'); return false; }
    this.cur = { g: hex(rand(6)), n: o ? o.n + 1 : 0, moves: [], land, white: 0, over: null, at: Date.now() }; await this.sit(0, name(nm) || 'Player 1'); await this.push({}); return true;
  }
  async join(word, nm, say, seat) {
    if (!await this.reach(word, say)) return false; const run = this.run; let o = null; for (let i = 0; i < 100 && !o; i++) { o = await this.gather(2600); if (run !== this.run) return false; if (!o) { for (const l of this.links) if (l.up) l.ask(); say('Nothing under that word yet. Check the spelling, or wait here while your friend starts it.'); } } if (!o) { this.stop(); return false; }
    const p = [this.box.p0[o.g], this.box.p1[o.g]], mine = p.findIndex(x => x?.id === this.id()), me = seat ?? (mine >= 0 ? mine : p[1] ? -1 : 1); if (me < 0) { this.stop(); say('', p.map((x, i) => x?.name || 'Player ' + (i + 1))); return false; } this.cur = o; this.names = p.map(x => x?.name || ''); this.seats = p; await this.sit(me, (mine >= 0 || seat !== undefined) && this.names[me] || name(nm) || 'Player ' + (me + 1)); this.keep(); this.hello(); return true;
  }
  async resume() { const o = this.stored(); if (!o || !await this.start(o.word)) return false; this.cur = o.cur; this.names = o.names; await this.sit(o.me, o.names[o.me] || 'Player ' + (o.me + 1)); return true; }
  rematch() { const a = this.cur; if (this.done(a)) return this.push({ n: a.n + 1, moves: [], white: 1 - a.white, over: null }); }
  resign() { return this.push({ over: { w: 1 - this.me } }); }
}
export const joinLink = w => location.origin + location.pathname + '#join=' + encodeURIComponent(w);
