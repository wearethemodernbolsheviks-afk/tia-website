// Takes out of a video what the phone wrote into it (the place, the model, the date), without touching the picture or the sound.
// MP4 and MOV are boxes inside boxes: the boxes that hold notes are renamed "free" and filled with zeros, so nothing else has to move. WebM: its Tags become Void.
export function scrub(buf) {
  const b = new Uint8Array(buf), v = new DataView(buf); let n = 0; const name = (p) => String.fromCharCode(b[p], b[p + 1], b[p + 2], b[p + 3]);
  const wipe = (p, e, head) => { b.set([102, 114, 101, 101], p + 4); b.fill(0, p + head, e); n++; };
  const walk = (p, end) => {
    while (p + 8 <= end) {
      let s = v.getUint32(p), h = 8; const t = name(p + 4); if (s === 1) { if (p + 16 > end) return; s = v.getUint32(p + 8) * 4294967296 + v.getUint32(p + 12); h = 16; } else if (s === 0) s = end - p; if (s < h || p + s > end) return; const e = p + s;
      if (t === 'udta' || t === 'meta' || t === 'uuid' || t === '©xyz' || t === 'XMP_') wipe(p, e, h);
      else if (t === 'mvhd' || t === 'tkhd' || t === 'mdhd') b.fill(0, p + h + 4, p + h + 4 + (b[p + h] === 1 ? 16 : 8));   // when it was filmed
      else if (t === 'trak' && notes(p + h, e)) wipe(p, e, h);
      else if (t === 'moov' || t === 'trak' || t === 'mdia' || t === 'moof' || t === 'traf') walk(p + h, e);
      p = e;
    }
  };
  const notes = (p, end) => { for (let q = p; q + 20 < end; q++) if (b[q] === 104 && name(q) === 'hdlr') return !['vide', 'soun'].includes(name(q + 12)); return false; };   // a track that is neither picture nor sound (iPhones keep one)
  if (b[0] === 0x1a && b[1] === 0x45) {
    const num = (p, id) => { const z = Math.clz32(b[p]) - 23; if (z < 1 || z > 8 || p + z > b.length) return null; let x = id ? b[p] : b[p] & (255 >> z), all = !id && x === (255 >> z); for (let i = 1; i < z; i++) { x = x * 256 + b[p + i]; if (b[p + i] !== 255) all = false; } return [x, z, all]; };
    const els = (p, end) => { while (p + 2 <= end) { const i = num(p, true), l = i && num(p + i[1]); if (!l) return; const from = p + i[1] + l[1], open = l[2], e = open ? end : from + l[0]; if (e > end) return;
      if (i[0] === 0x18538067 || i[0] === 0x1549a966) els(from, e);                                              // the whole file, and its info
      else if (i[0] === 0x7ba9) { b.fill(32, from, e); n++; }                                                     // its title
      else if (i[0] === 0x4461) { b.fill(0, from, e); }                                                           // the date
      else if (i[0] === 0x1254c367 || i[0] === 0x1941a469) { const rest = e - p - 9; if (rest >= 0) { b.fill(0, p, e); b[p] = 0xec; b[p + 1] = 1; for (let k = 0, x = rest; k < 7; k++) { b[p + 8 - k] = x % 256; x = Math.floor(x / 256); } n++; } }   // tags and attached files
      if (open) return; p = e; } };
    els(0, b.length);
  }
  else walk(0, b.length);
  return n;
}
