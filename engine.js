/* Lanternfall rules, opponent and move judge. Runs both on the page and in a worker. */
(function (G) {
'use strict';
const VAL = [0, 100, 320, 330, 500, 900, 20000];
const CH = { p: 1, n: 2, b: 3, r: 4, q: 5, k: 6 }, NAME = ' pnbrqk';
const N_ = [31, 33, 14, 18, -31, -33, -14, -18], B_ = [15, 17, -15, -17], R_ = [1, -1, 16, -16], K_ = [...B_, ...R_];
const DIRS = [0, 0, N_, B_, R_, K_, K_];
const CAP = 1, EP = 2, CASTLE = 4, DBL = 8;
const START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1';
/* piece-square tables, a8 first */
const T = [null,
[0,0,0,0,0,0,0,0,50,50,50,50,50,50,50,50,10,10,20,30,30,20,10,10,5,5,10,27,27,10,5,5,0,0,0,24,24,0,0,0,5,-5,-8,2,2,-10,-5,5,5,10,10,-22,-22,10,10,5,0,0,0,0,0,0,0,0],
[-50,-40,-30,-30,-30,-30,-40,-50,-40,-20,0,0,0,0,-20,-40,-30,0,10,15,15,10,0,-30,-30,5,15,20,20,15,5,-30,-30,0,15,20,20,15,0,-30,-30,5,12,15,15,12,5,-30,-40,-20,0,5,5,0,-20,-40,-50,-35,-30,-30,-30,-30,-35,-50],
[-20,-10,-10,-10,-10,-10,-10,-20,-10,0,0,0,0,0,0,-10,-10,0,5,10,10,5,0,-10,-10,5,5,10,10,5,5,-10,-10,0,12,10,10,12,0,-10,-10,10,10,10,10,10,10,-10,-10,8,0,2,2,0,8,-10,-20,-10,-14,-10,-10,-14,-10,-20],
[0,0,0,0,0,0,0,0,5,12,12,12,12,12,12,5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,-5,0,0,0,0,0,0,-5,0,0,2,8,8,4,0,0],
[-20,-10,-10,-5,-5,-10,-10,-20,-10,0,0,0,0,0,0,-10,-10,0,5,5,5,5,0,-10,-5,0,5,5,5,5,0,-5,0,0,5,5,5,5,0,-5,-10,2,5,2,2,2,0,-10,-10,0,3,2,2,0,0,-10,-20,-10,-10,0,-5,-10,-10,-20],
[-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-30,-40,-40,-50,-50,-40,-40,-30,-20,-30,-30,-40,-40,-30,-30,-20,-10,-20,-20,-20,-20,-20,-20,-10,15,15,-5,-10,-10,-5,15,15,20,32,12,-5,0,8,34,20]];
const KE = [-50,-40,-30,-20,-20,-30,-40,-50,-30,-20,-10,0,0,-10,-20,-30,-30,-10,20,30,30,20,-10,-30,-30,-10,30,40,40,30,-10,-30,-30,-10,30,40,40,30,-10,-30,-30,-10,20,30,30,20,-10,-30,-30,-30,0,0,0,0,-30,-30,-50,-30,-30,-30,-30,-30,-30,-50];
let seed = 90210; const rnd = () => { seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; return seed | 0; };
const Z1 = [], Z2 = []; for (let i = 0; i < 13 * 128; i++) { Z1.push(rnd()); Z2.push(rnd()); }
const ZS = [rnd(), rnd()], ZC = [], ZE = []; for (let i = 0; i < 16; i++) ZC.push([rnd(), rnd()]); for (let i = 0; i < 128; i++) ZE.push([rnd(), rnd()]);
const sq = s => (s.charCodeAt(0) - 97) + 16 * (s.charCodeAt(1) - 49), nm = s => 'abcdefgh'[s & 7] + ((s >> 4) + 1);
const FR = m => m & 127, TO = m => (m >> 7) & 127, PR = m => (m >> 14) & 7, FL = m => m >> 17;
const mk = (f, t, p, fl) => f | t << 7 | p << 14 | fl << 17;
const RIGHTS = new Int8Array(128).fill(15); RIGHTS[4] = 12; RIGHTS[7] = 14; RIGHTS[0] = 13; RIGHTS[116] = 3; RIGHTS[119] = 11; RIGHTS[112] = 7;

class Pos {
  constructor(fen = START) {
    this.b = new Int8Array(128); this.side = 1; this.c = 0; this.ep = 0; this.half = 0; this.full = 1; this.k = [0, 0]; this.h1 = 0; this.h2 = 0; this.st = [];
    const [p, s, c, e, h, f] = fen.split(' '); let r = 7, x = 0;
    for (const q of p) { if (q === '/') { r--; x = 0; } else if (q > '0' && q < '9') x += +q; else { const l = q.toLowerCase(), v = CH[l] * (q === l ? -1 : 1); this.put(r * 16 + x, v); x++; } }
    this.side = s === 'b' ? -1 : 1; for (const q of c || '-') this.c |= { K: 1, Q: 2, k: 4, q: 8 }[q] || 0; if (e && e !== '-') this.ep = sq(e); this.half = +h || 0; this.full = +f || 1;
    if (this.side < 0) { this.h1 ^= ZS[0]; this.h2 ^= ZS[1]; } this.h1 ^= ZC[this.c][0]; this.h2 ^= ZC[this.c][1]; this.h1 ^= ZE[this.ep][0]; this.h2 ^= ZE[this.ep][1];
  }
  put(s, v) { const i = (v + 6) * 128 + s; this.b[s] = v; this.h1 ^= Z1[i]; this.h2 ^= Z2[i]; if (v === 6) this.k[0] = s; else if (v === -6) this.k[1] = s; }
  rem(s) { const i = (this.b[s] + 6) * 128 + s; this.b[s] = 0; this.h1 ^= Z1[i]; this.h2 ^= Z2[i]; }
  fen() {
    let o = ''; for (let r = 7; r >= 0; r--) { let e = 0; for (let x = 0; x < 8; x++) { const v = this.b[r * 16 + x]; if (!v) { e++; continue; } if (e) { o += e; e = 0; } const l = NAME[Math.abs(v)]; o += v > 0 ? l.toUpperCase() : l; } if (e) o += e; if (r) o += '/'; }
    let c = ''; for (const [q, b] of [['K', 1], ['Q', 2], ['k', 4], ['q', 8]]) if (this.c & b) c += q;
    return `${o} ${this.side > 0 ? 'w' : 'b'} ${c || '-'} ${this.ep ? nm(this.ep) : '-'} ${this.half} ${this.full}`;
  }
  key() { return this.h1 + '|' + this.h2; }
  attacked(s, by) {
    const b = this.b; let t = s - 16 * by; if (!((t - 1) & 0x88) && b[t - 1] === by) return true; if (!((t + 1) & 0x88) && b[t + 1] === by) return true;
    for (const d of N_) { t = s + d; if (!(t & 0x88) && b[t] === 2 * by) return true; }
    for (const d of K_) { t = s + d; if (!(t & 0x88) && b[t] === 6 * by) return true; }
    for (const d of B_) { t = s + d; while (!(t & 0x88)) { const v = b[t]; if (v) { if (v === 3 * by || v === 5 * by) return true; break; } t += d; } }
    for (const d of R_) { t = s + d; while (!(t & 0x88)) { const v = b[t]; if (v) { if (v === 4 * by || v === 5 * by) return true; break; } t += d; } }
    return false;
  }
  inCheck(s = this.side) { return this.attacked(this.k[s > 0 ? 0 : 1], -s); }
  gen(caps) {
    const o = [], b = this.b, S = this.side;
    for (let f = 0; f < 120; f++) {
      if (f & 0x88) { f += 7; continue; } const v = b[f] * S; if (v <= 0) continue;
      if (v === 1) {
        const last = S > 0 ? 7 : 0, d = 16 * S; let t = f + d; const pr = (t >> 4) === last;
        if (!b[t]) { if (pr) { for (const p of caps ? [5] : [5, 2, 4, 3]) o.push(mk(f, t, p, 0)); } else if (!caps) { o.push(mk(f, t, 0, 0)); if ((f >> 4) === (S > 0 ? 1 : 6) && !b[t + d]) o.push(mk(f, t + d, 0, DBL)); } }
        for (const e of [d - 1, d + 1]) { t = f + e; if (t & 0x88) continue; if (b[t] * S < 0) { if (pr) for (const p of [5, 2, 4, 3]) o.push(mk(f, t, p, CAP)); else o.push(mk(f, t, 0, CAP)); } else if (t === this.ep && this.ep) o.push(mk(f, t, 0, CAP | EP)); }
      } else {
        const sl = v > 2 && v < 6; for (const d of DIRS[v]) { let t = f + d; while (!(t & 0x88)) { const w = b[t] * S; if (w > 0) break; if (w < 0) { o.push(mk(f, t, 0, CAP)); break; } if (!caps) o.push(mk(f, t, 0, 0)); if (!sl) break; t += d; } }
        if (v === 6 && !caps) { const r = S > 0 ? this.c & 3 : this.c >> 2; if (r && !this.attacked(f, -S)) { if (r & 1 && !b[f + 1] && !b[f + 2] && !this.attacked(f + 1, -S)) o.push(mk(f, f + 2, 0, CASTLE)); if (r & 2 && !b[f - 1] && !b[f - 2] && !b[f - 3] && !this.attacked(f - 1, -S)) o.push(mk(f, f - 2, 0, CASTLE)); } }
      }
    } return o;
  }
  make(m) {
    const f = FR(m), t = TO(m), fl = FL(m), p = PR(m), S = this.side, v = this.b[f]; const cs = fl & EP ? t - 16 * S : t, cp = fl & CAP ? this.b[cs] : 0;
    this.st.push([m, cp, this.c, this.ep, this.half, this.h1, this.h2]);
    if (cp) this.rem(cs); this.rem(f); this.put(t, p ? p * S : v);
    if (fl & CASTLE) { const a = t > f ? f + 3 : f - 4, z = t > f ? f + 1 : f - 1, r = this.b[a]; this.rem(a); this.put(z, r); }
    this.h1 ^= ZC[this.c][0] ^ ZE[this.ep][0]; this.h2 ^= ZC[this.c][1] ^ ZE[this.ep][1];
    this.c &= RIGHTS[f] & RIGHTS[t]; this.ep = fl & DBL ? f + 16 * S : 0;
    this.h1 ^= ZC[this.c][0] ^ ZE[this.ep][0] ^ ZS[0]; this.h2 ^= ZC[this.c][1] ^ ZE[this.ep][1] ^ ZS[1];
    this.half = cp || Math.abs(v) === 1 ? 0 : this.half + 1; if (S < 0) this.full++; this.side = -S;
    if (this.attacked(this.k[S > 0 ? 0 : 1], -S)) { this.unmake(); return false; } return true;
  }
  unmake() {
    const [m, cp, c, ep, half, h1, h2] = this.st.pop(), f = FR(m), t = TO(m), fl = FL(m), S = -this.side; this.side = S; if (S < 0) this.full--;
    const v = PR(m) ? S : this.b[t]; this.b[t] = 0; this.b[f] = v; if (v * S === 6) this.k[S > 0 ? 0 : 1] = f; if (cp) this.b[fl & EP ? t - 16 * S : t] = cp;
    if (fl & CASTLE) { const a = t > f ? f + 3 : f - 4, z = t > f ? f + 1 : f - 1; this.b[a] = this.b[z]; this.b[z] = 0; }
    this.c = c; this.ep = ep; this.half = half; this.h1 = h1; this.h2 = h2;
  }
  legal() { return this.gen().filter(m => { if (!this.make(m)) return false; this.unmake(); return true; }); }
  null_() { this.st.push([0, 0, this.c, this.ep, this.half, this.h1, this.h2]); this.h1 ^= ZE[this.ep][0] ^ ZE[0][0] ^ ZS[0]; this.h2 ^= ZE[this.ep][1] ^ ZE[0][1] ^ ZS[1]; this.ep = 0; this.side = -this.side; }
  unnull() { const s = this.st.pop(); this.ep = s[3]; this.h1 = s[5]; this.h2 = s[6]; this.side = -this.side; }
  /* every square a piece attacks (stops at the first blocker, which counts) */
  hits(s) {
    const v = this.b[s], a = Math.abs(v), S = Math.sign(v), o = []; if (!a) return o; if (a === 1) { for (const e of [16 * S - 1, 16 * S + 1]) if (!((s + e) & 0x88)) o.push(s + e); return o; }
    const sl = a > 2 && a < 6; for (const d of DIRS[a]) { let t = s + d; while (!(t & 0x88)) { o.push(t); if (this.b[t] || !sl) break; t += d; } } return o;
  }
  attackers(t, by) { const o = []; for (let s = 0; s < 120; s++) { if (s & 0x88) { s += 7; continue; } if (this.b[s] * by > 0 && this.hits(s).includes(t)) o.push(s); } return o; }
  see(t, by) { /* material won if `by` starts trading on t */
    const v = Math.abs(this.b[t]); if (!v) return 0; const A = this.attackers(t, by); if (!A.length) return 0; A.sort((x, y) => Math.abs(this.b[x]) - Math.abs(this.b[y]));
    const a = A[0], av = this.b[a], tv = this.b[t]; if (Math.abs(av) === 6 && this.attackers(t, -by).length) return 0; this.b[t] = av; this.b[a] = 0; const g = VAL[v] - this.see(t, -by); this.b[a] = av; this.b[t] = tv; return Math.max(0, g);
  }
  san(m) {
    const f = FR(m), t = TO(m), fl = FL(m), a = Math.abs(this.b[f]); let s; if (fl & CASTLE) s = t > f ? 'O-O' : 'O-O-O';
    else if (a === 1) s = (fl & CAP ? nm(f)[0] + 'x' : '') + nm(t) + (PR(m) ? '=' + NAME[PR(m)].toUpperCase() : '');
    else { const o = this.legal().filter(x => x !== m && TO(x) === t && this.b[FR(x)] === this.b[f]); let d = ''; if (o.length) d = o.every(x => (FR(x) & 7) !== (f & 7)) ? nm(f)[0] : o.every(x => (FR(x) >> 4) !== (f >> 4)) ? nm(f)[1] : nm(f); s = NAME[a].toUpperCase() + d + (fl & CAP ? 'x' : '') + nm(t); }
    this.make(m); if (this.inCheck()) s += this.legal().length ? '+' : '#'; this.unmake(); return s;
  }
  thin() { let n = 0; for (let s = 0; s < 120; s++) { if (s & 0x88) { s += 7; continue; } const a = Math.abs(this.b[s]); if (a === 1 || a === 4 || a === 5) return false; if (a === 2 || a === 3) n++; } return n < 2; }
}
/* ---------- evaluation and search ---------- */
function evaluate(P) {
  const b = P.b; let mg = 0, ph = 0, kw = 0, kb = 0, bw = 0, bb = 0; const pw = [0, 0, 0, 0, 0, 0, 0, 0], pb = [0, 0, 0, 0, 0, 0, 0, 0], ps = [], rk = [];
  for (let s = 0; s < 120; s++) {
    if (s & 0x88) { s += 7; continue; } const v = b[s]; if (!v) continue; const a = v > 0 ? v : -v, r = s >> 4, x = s & 7, i = (v > 0 ? 7 - r : r) * 8 + x; let q = 0;
    if (a === 6) { if (v > 0) kw = s; else kb = s; continue; } q = VAL[a] + T[a][i];
    if (a === 1) { ps.push(s); if (v > 0) pw[x]++; else pb[x]++; } else { ph += a === 5 ? 4 : a === 4 ? 2 : 1; if (a === 4) rk.push(s); if (a === 3) { if (v > 0) bw++; else bb++; } if (a > 1 && a < 6) { let n = 0; for (const d of DIRS[a]) { let t = s + d; while (!(t & 0x88)) { n++; if (b[t] || a === 2) break; t += d; } } q += a === 5 ? n : n * 3; } }
    mg += v > 0 ? q : -q;
  }
  if (bw > 1) mg += 30; if (bb > 1) mg -= 30;
  for (const s of ps) { const v = b[s], x = s & 7, r = s >> 4; const me = v > 0 ? pw : pb; if (me[x] > 1) mg -= v * 9; if (!(me[x - 1] || me[x + 1])) mg -= v * 11; let pass = true; for (let q = r + v; q > 0 && q < 7 && pass; q += v) for (const y of [x - 1, x, x + 1]) if (y >= 0 && y < 8 && b[q * 16 + y] === -v) { pass = false; break; } if (pass) { const k = v > 0 ? r : 7 - r; mg += v * (k * k * 3 + (ph < 8 ? k * k * 2 : 0)); } }
  for (const s of rk) { const v = Math.sign(b[s]), x = s & 7; if (!(v > 0 ? pw : pb)[x]) mg += v * ((v > 0 ? pb : pw)[x] ? 10 : 22); }
  const e = Math.min(1, ph / 24), W = (7 - (kw >> 4)) * 8 + (kw & 7), Bk = (kb >> 4) * 8 + (kb & 7); mg += T[6][W] * e + KE[W] * (1 - e) - T[6][Bk] * e - KE[Bk] * (1 - e);
  const shield = (k, d, p) => { let n = 0; for (const e of [-1, 0, 1]) { const t = k + 16 * d + e; if (!(t & 0x88) && b[t] === p) n++; } return n; }; mg += (shield(kw, 1, 1) - shield(kb, -1, -1)) * 11 * e;
  if (ph < 8 && Math.abs(mg) > 250) { const w = mg > 0 ? kb : kw, o = mg > 0 ? kw : kb; const ed = Math.abs((w & 7) - 3.5) + Math.abs((w >> 4) - 3.5), ds = Math.abs((w & 7) - (o & 7)) + Math.abs((w >> 4) - (o >> 4)); mg += Math.sign(mg) * (ed * 9 - ds * 4); }
  return (mg | 0) * P.side + 8;
}
const TS = 1 << 18, tk = new Int32Array(TS), tm = new Int32Array(TS), tv = new Int16Array(TS), td = new Int8Array(TS), tf = new Int8Array(TS);
const INF = 32000, MATE = 30000; let nodes = 0, stop = false, deadline = 0, hist = new Int32Array(128 * 128), kill = [], past = new Set();
const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
function order(P, ms, hm, ply) { const b = P.b, k = kill[ply] || [0, 0], s = ms.map(m => { if (m === hm) return 1e9; const fl = FL(m); if (fl & CAP) return 1e7 + VAL[Math.abs(b[TO(m)]) || 1] * 16 - VAL[Math.abs(b[FR(m)])] / 10; if (PR(m)) return 9e6 + PR(m); if (m === k[0]) return 8e6; if (m === k[1]) return 7e6; return hist[FR(m) * 128 + TO(m)]; }); const ix = ms.map((_, i) => i).sort((a, c) => s[c] - s[a]); return ix.map(i => ms[i]); }
function qs(P, a, be, ply) {
  if ((++nodes & 1023) === 0 && now() > deadline) stop = true; if (stop) return 0;
  const chk = ply < 40 && P.inCheck(); let best = -INF; if (!chk) { best = evaluate(P); if (best >= be) return best; if (best > a) a = best; }
  let n = 0; for (const m of order(P, P.gen(!chk), 0, 99)) { if (!chk && !PR(m) && best + VAL[Math.abs(P.b[TO(m)]) || 1] + 200 < a) continue; if (!chk && VAL[Math.abs(P.b[FR(m)])] > VAL[Math.abs(P.b[TO(m)]) || 1] + 50 && P.see(TO(m), P.side) <= 0) continue; if (!P.make(m)) continue; n++; const s = -qs(P, -be, -a, ply + 1); P.unmake(); if (stop) return 0; if (s > best) { best = s; if (s > a) a = s; if (a >= be) break; } }
  return chk && !n ? -MATE + ply : best;
}
function search(P, d, a, be, ply, nul) {
  if (ply && (P.half >= 100 || past.has(P.key()) || P.thin())) return 0; const chk = P.inCheck(); if (chk && ply < 30) d++; if (d <= 0) return qs(P, a, be, ply); if ((++nodes & 1023) === 0 && now() > deadline) stop = true; if (stop) return 0;
  const ix = P.h1 & (TS - 1); let hm = 0; if (tk[ix] === P.h2) { hm = tm[ix]; if (ply && td[ix] >= d) { let v = tv[ix]; if (v > 29000) v -= ply; else if (v < -29000) v += ply; const f = tf[ix]; if (f === 0 || (f === 1 && v >= be) || (f === 2 && v <= a)) return v; } }
  if (nul && !chk && d >= 3 && be < 29000) { let big = false; for (let s = 0; s < 120 && !big; s++) { if (s & 0x88) { s += 7; continue; } const v = P.b[s] * P.side; big = v > 1 && v < 6; } if (big && evaluate(P) >= be) { P.null_(); const v = -search(P, d - 3, -be, -be + 1, ply + 1, false); P.unnull(); if (stop) return 0; if (v >= be) return v > 29000 ? be : v; } }
  let best = -INF, bm = 0, n = 0; const a0 = a;
  for (const m of order(P, P.gen(), hm, ply)) {
    const quiet = !(FL(m) & CAP) && !PR(m); if (!P.make(m)) continue; n++; let s; if (n === 1) s = -search(P, d - 1, -be, -a, ply + 1, true); else { let r = d >= 3 && n > 4 && quiet && !chk && !P.inCheck() ? (n > 12 ? 2 : 1) : 0; s = -search(P, d - 1 - r, -a - 1, -a, ply + 1, true); if (s > a && (r || s < be)) s = -search(P, d - 1, -be, -a, ply + 1, true); }
    P.unmake(); if (stop) return 0; if (s > best) { best = s; bm = m; if (s > a) a = s; if (a >= be) { if (quiet) { const k = kill[ply] || (kill[ply] = [0, 0]); if (k[0] !== m) { k[1] = k[0]; k[0] = m; } hist[FR(m) * 128 + TO(m)] += d * d; } break; } }
  }
  if (!n) return chk ? -MATE + ply : 0;
  let v = best; if (v > 29000) v += ply; else if (v < -29000) v -= ply; tk[ix] = P.h2; tm[ix] = bm; tv[ix] = v; td[ix] = d; tf[ix] = best >= be ? 1 : best <= a0 ? 2 : 0; return best;
}
/* scores every legal move; those far behind the best only get a ceiling */
function analyse(fen, ms = 700, maxD = 12, keys = []) {
  const P = new Pos(fen); past = new Set(keys); past.delete(P.key()); hist.fill(0); kill = []; nodes = 0; stop = false; deadline = now() + ms; let R = P.legal().map(m => ({ m, s: 0 })), out = R, depth = 0;
  for (let d = 1; d <= maxD; d++) { let best = -INF; const cur = []; for (const r of R) { P.make(r.m); const lo = Math.max(-INF, best - 380); const s = P.legal().length === 0 ? (P.inCheck() ? MATE - 1 : 0) : -search(P, d - 1, -INF, -lo, 1, true); P.unmake(); if (stop && d > 1) break; cur.push({ m: r.m, s: Math.max(s, lo === -INF ? -INF : lo) }); if (s > best) best = s; } if (stop && d > 1) break; cur.sort((x, y) => y.s - x.s); R = cur; out = cur; depth = d; if (best > 29000 && d >= 3 && MATE - best <= d) break; if (R.length < 2 && d > 3) break; stop = false; if (now() > deadline) break; }
  return { fen, depth, nodes, list: out };
}
/* ---------- the judge ---------- */
const wp = c => 1 / (1 + Math.exp(-.0037 * Math.max(-3000, Math.min(3000, c))));
const worth = a => a === 6 ? 2000 : VAL[a];
function bestGrab(P) { let g = 0, at = 0, by = 0; for (const c of P.legal()) if (FL(c) & CAP) { const v = VAL[Math.abs(P.b[TO(c)]) || 1]; P.make(c); const x = v - P.see(TO(c), P.side); P.unmake(); if (x > g) { g = x; at = TO(c); by = FR(c); } } return { g, at, by }; }
function judge(an, m) {
  const P = new Pos(an.fen), S = P.side, f = FR(m), t = TO(m), fl = FL(m), a = Math.abs(P.b[f]), L = an.list, top = L[0].s, me = (L.find(x => x.m === m) || { s: top - 400 }).s, alt = L.find(x => x.m !== m), idx = L.findIndex(x => x.m === m);
  const loss = wp(top) - wp(me), tactics = [], opp = -S, cap = fl & CAP ? Math.abs(P.b[fl & EP ? t - 16 * S : t]) : 0;
  const slides = []; for (let s = 0; s < 120; s++) { if (s & 0x88) { s += 7; continue; } const v = P.b[s] * S; if (v > 2 && v < 6 && s !== f) slides.push([s, new Set(P.hits(s))]); }
  const g0 = bestGrab(P); const recap = P.st.length === 0 && cap && an.last === t; const wasChk = P.inCheck(); P.make(m);
  const chk = P.inCheck(), mate = !P.legal().length, mine = PR(m) || a, checkers = chk ? P.attackers(P.k[opp > 0 ? 0 : 1], S) : [];
  /* what can the enemy win now? */ const lossy = bestGrab(P), sac = lossy.g - (cap ? VAL[cap] : 0) - (PR(m) ? 800 : 0), sacAt = lossy.at;
  const hit = q => { const v = P.b[q] * opp; if (v <= 0) return 0; if (v === 6) return 2000; return P.see(q, S); };
  /* discovered */ for (const [s, h] of slides) for (const q of P.hits(s)) if (!h.has(q) && q !== t && P.b[q] * opp > 0) { const df = Math.sign((q & 7) - (s & 7)) + 16 * Math.sign((q >> 4) - (s >> 4)); let on = false; for (let u = s + df; u !== q && !(u & 0x88); u += df) if (u === f) on = true; if (on && (P.b[q] * opp === 6 || hit(q) >= 100)) tactics.push({ k: P.b[q] * opp === 6 ? 'discheck' : 'discover', from: s, to: [q], w: worth(P.b[q] * opp) }); }
  if (checkers.length > 1) tactics.push({ k: 'double', from: t, to: [P.k[opp > 0 ? 0 : 1]], also: checkers, w: 2500 });
  const safe = P.see(t, opp) <= (cap ? VAL[cap] : 0);
  const tg = P.hits(t).filter(q => P.b[q] * opp > 0 && (P.b[q] * opp === 6 || worth(P.b[q] * opp) > worth(mine) + 20 || (P.b[q] * opp > 1 && hit(q) >= 250))); if (tg.length > 1 && safe) tactics.push({ k: 'fork', from: t, to: tg, w: 900 + tg.length * 50 });
  if (mine > 2 && mine < 6) for (const d of DIRS[mine]) { let q = t + d, one = 0; while (!(q & 0x88)) { const v = P.b[q] * opp; if (v < 0) break; if (v > 0) { if (!one) one = q; else { const A = P.b[one] * opp, Bv = v; if (safe && A !== 6 && A > 1 && worth(Bv) > worth(A) + 50 && worth(Bv) > worth(mine) + 50) tactics.push({ k: 'pin', from: t, to: [one, q], w: 700 }); else if (safe && worth(A) > worth(Bv) + 100 && Bv > 1 && worth(A) > worth(mine) + 50) tactics.push({ k: 'skewer', from: t, to: [one, q], w: 800 }); break; } } q += d; } }
  /* quiet threats: what happens if the enemy does nothing? */
  let threat = null; if (!chk && !mate) { P.null_(); if (!P.inCheck(opp)) { let mt = 0; for (const x of P.legal()) { P.make(x); if (P.inCheck() && !P.legal().length) mt = x; P.unmake(); if (mt) break; } if (mt) threat = { k: 'matethreat', from: FR(mt), to: [P.k[opp > 0 ? 0 : 1]], w: 1500 }; else { const g = bestGrab(P); if (g.g >= 200 && g.g > g0.g + 100) threat = { k: 'threat', from: g.by, to: [g.at], w: 300 + g.g / 10 }; } } P.unnull(); }
  if (threat && !tactics.length) tactics.push(threat); else if (threat && threat.k === 'matethreat') tactics.push(threat);
  tactics.sort((x, y) => y.w - x.w);
  const mateIn = top > 29000 ? Math.ceil((MATE - me) / 2) : 0, only = L.length === 1; let q;
  const sound = loss < .02 && me > -60, realSac = sac >= 180 && Math.abs(P.b[sacAt]) > 1 && !wasChk;
  if (mate) q = 'mate';
  if (!q && realSac && sound && !only && (me > 29000 || !alt || wp(alt.s) < .985)) q = 'brilliant';
  if (!q && !only && idx === 0 && alt && wp(top) - wp(alt.s) > .13 && !recap && me > -150 && (!cap || VAL[cap] < 300 || tactics.length)) q = 'great';
  if (!q) q = only || loss < .004 ? 'best' : loss < .025 ? 'excellent' : loss < .06 ? 'good' : loss < .12 ? 'inaccuracy' : loss < .22 ? 'mistake' : 'blunder';
  if (mate && realSac === true && !only) q = 'mate';
  const r = { m, q, loss, score: me * S, before: top * S, chk, mate, cap, sac: realSac && sound ? sacAt : 0, sacv: sac, tactics, mateIn, only, best: L[0].m }; P.unmake(); return r;
}
/* how each piece feels about where it stands */
function moods(P, last) {
  const o = {}, S = [1, -1];
  for (let s = 0; s < 120; s++) {
    if (s & 0x88) { s += 7; continue; } const v = P.b[s]; if (!v) continue; const c = Math.sign(v), a = Math.abs(v), en = P.attackers(s, -c), fr = P.attackers(s, c); let e = 'calm', by = 0;
    if (a === 6) { if (en.length) { e = 'dread'; by = en[0]; } else e = 'resolve'; } else {
      const g = P.see(s, -c); const kq = P.k[c > 0 ? 0 : 1]; const pv = P.b[s]; P.b[s] = 0; const pinned = !P.attacked(kq, -c) ? false : (P.b[s] = pv, !P.attacked(kq, -c)); P.b[s] = pv;
      const prey = P.hits(s).filter(q => P.b[q] * c < 0 && P.see(q, c) >= 100).sort((x, y) => Math.abs(P.b[y]) - Math.abs(P.b[x]));
      if (g > 0) { e = 'fear'; by = en[0]; } else if (pinned) { e = 'bound'; by = kq; } else if (prey.length && P.side === c) { e = 'hunger'; by = prey[0]; } else if (en.length) { e = 'defiance'; by = en[0]; } else if (a === 1 && (c > 0 ? s >> 4 : 7 - (s >> 4)) >= 5) e = 'hope'; else if (!P.hits(s).some(q => P.b[q] * c <= 0) && a > 2) e = 'longing'; else if (!fr.length && (c > 0 ? s >> 4 : 7 - (s >> 4)) > 2) e = 'lonely'; else if (fr.length > 1) e = 'kinship'; }
    o[s] = { e, by };
  } return o;
}
const API = { Pos, START, analyse, judge, moods, evaluate, sq, nm, FR, TO, PR, FL, CAP, EP, CASTLE, DBL, VAL, NAME, MATE, wp };
G.LF = API;
if (typeof document === 'undefined' && typeof postMessage === 'function' && typeof importScripts === 'function') onmessage = e => { const d = e.data; const r = analyse(d.fen, d.ms, d.depth, d.keys || []); postMessage({ id: d.id, r }); };
})(typeof self !== 'undefined' ? self : globalThis);
