"""The proof sheet: a design as the eye needs to see it, in one picture.

A drawing, a picture or a page, squinted, grey, in one colour, at real small sizes and cut to a square and a circle.
On request repeated, in folds, turned, without a part, or beside another version. Under it stand facts only: what
is certain, what is worth a look and what was not checked. What it is worth is for the person who looks.

Drawings are shown as pictures, so nothing in them can run or load. Pages are opened with every way out closed.
"""
import base64
import contextlib
import functools
import http.server
import json
import mimetypes
import os
import re
import sys
import tempfile
import threading
import time
import urllib.parse

import faults
import look
import parts
import render
import store

SETTING = "faults"  # what finish() says are measured faults, like the others there
KINDS = ("mark", "icon", "poster", "pattern", "page")
WORDS = {"icon": {"icon", "icons", "favicon", "glyph", "glyphs", "ico"},
         "pattern": {"pattern", "patterns", "tile", "tiles", "seamless", "wallpaper", "texture", "swatch"},
         "poster": {"poster", "posters", "flyer", "cover", "banner", "leaflet", "illustration", "scene", "photo"},
         "mark": {"logo", "logos", "logomark", "logotype", "mark", "wordmark", "brand", "emblem", "badge", "crest", "seal", "monogram"}}
PEOPLE = {"avatar", "avatars", "user", "person", "people", "profile", "portrait", "face"}  # these are cut by a circle on purpose
TAG = re.compile(r"<svg\b[^>]*>", re.S)
PICTURE = re.compile(r"\.(?:png|jpe?g|webp|gif)$", re.I)
KEPT, MOST = 8, 6  # sheets of one design, and drawings that finish() measures
BIG = 25_000_000  # bytes of one picture

LAB = r"""
const Lab = (() => {
  const NS = 'http://www.w3.org/2000/svg', LIN = Float64Array.from({length: 256}, (_, v) => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
  const board = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return c; };
  const pen = (c) => c.getContext('2d', {willReadFrequently: true});
  const pixels = (c) => pen(c).getImageData(0, 0, c.width, c.height).data;
  const lab = (r, g, b) => { r = LIN[r]; g = LIN[g]; b = LIN[b];
    const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s]; };
  const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const picture = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('the browser cannot show it as a picture')); i.src = src; });
  const number = (t) => /^\s*[\d.]+(?:px)?\s*$/.test(t || '') ? parseFloat(t) : 0;

  // An SVG or a picture, ready to be drawn at any size. `box` is its own frame.
  const open = async (item) => {
    if (item.src) { const img = await picture(item.src); return {...item, img, box: [0, 0, img.naturalWidth, img.naturalHeight]}; }
    const doc = new DOMParser().parseFromString(item.svg, 'image/svg+xml'), wrong = doc.querySelector('parsererror'), root = doc.documentElement;
    if (wrong) throw new Error('the file is broken. ' + wrong.textContent.replace(/^.*?(error on line)/s, '$1').replace(/Below is.*/s, '').trim());
    if (root.namespaceURI !== NS) throw new Error('it has no xmlns="' + NS + '", so a browser shows nothing when it is used as a picture');
    const w = number(root.getAttribute('width')), h = number(root.getAttribute('height'));
    let box = (root.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
    if (box.length !== 4 || !(box[2] > 0 && box[3] > 0)) box = [0, 0, w || 300, h || 150];
    const view = box;
    if (w && h && Math.abs(w / h / (box[2] / box[3]) - 1) > 0.01 && !/none/.test(root.getAttribute('preserveAspectRatio') || '')) {
      const k = Math.min(w / box[2], h / box[3]), W = w / k, H = h / k; box = [box[0] - (W - box[2]) / 2, box[1] - (H - box[3]) / 2, W, H]; }
    return {...item, doc, box, view};
  };
  const named = (doc) => [...doc.querySelectorAll('[id]')].filter((e) => !e.closest('defs,symbol,clipPath,mask,pattern,linearGradient,radialGradient,filter,marker') && e !== doc.documentElement).map((e) => e.id);
  const matching = (doc, part) => { let found = []; try { found = [...doc.querySelectorAll(part)]; } catch {} const own = doc.getElementById(part.replace(/^#/, '')); return (own ? [own] : found).filter((e) => e !== doc.documentElement); };

  const draw = async (it, w, h, {box = it.box, without = ''} = {}) => {
    const c = board(w, h), g = pen(c); w = c.width; h = c.height;
    if (it.img) { g.imageSmoothingQuality = 'high'; const kx = w / box[2], ky = h / box[3]; g.drawImage(it.img, -box[0] * kx, -box[1] * ky, it.box[2] * kx, it.box[3] * ky); return c; }
    const doc = it.doc.cloneNode(true), view = it.view || it.box; let root = doc.documentElement;
    if (without) matching(doc, without).forEach((e) => e.style.setProperty('display', 'none', 'important'));
    if (box.some((n, i) => n !== view[i])) { // More room around it. Percentages inside still count from its own frame, so that frame stays, and shows what lies outside.
      const inner = root; root = doc.createElementNS(NS, 'svg'); doc.replaceChild(root, inner); root.append(inner);
      ['x', 'y', 'width', 'height'].forEach((k, i) => { inner.setAttribute(k, view[i]); inner.style.setProperty(k, view[i] + 'px', 'important'); });
      inner.setAttribute('viewBox', view.join(' ')); inner.style.setProperty('overflow', 'visible', 'important'); for (const k of ['max-width', 'max-height', 'min-width', 'min-height']) inner.style.removeProperty(k); }
    root.setAttribute('viewBox', box.join(' ')); root.setAttribute('width', w); root.setAttribute('height', h); root.setAttribute('preserveAspectRatio', 'none');
    for (const p of ['width', 'height', 'max-width', 'max-height', 'min-width', 'min-height']) root.style.removeProperty(p);
    g.drawImage(await picture('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(doc))), 0, 0, w, h);
    return c;
  };

  const usual = (d, at) => { const n = {}; let best = null; for (const i of at) { const k = d[i + 3] < 16 ? 'clear' : (d[i] >> 3) + ',' + (d[i + 1] >> 3) + ',' + (d[i + 2] >> 3); (n[k] = n[k] || [0, i])[0]++; if (!best || n[k][0] > best[0]) best = n[k]; } return best; };

  // What is ground and what is ink. clear: nothing behind it. solid: one colour to the edges. plate: a filled tile or disc with something on it.
  const study = (c) => {
    const d = pixels(c), w = c.width, h = c.height, n = w * h, edge = [];
    for (let x = 0; x < w; x++) edge.push(x * 4, ((h - 1) * w + x) * 4); for (let y = 1; y < h - 1; y++) edge.push(y * w * 4, (y * w + w - 1) * 4);
    const at = (i) => lab(d[i], d[i + 1], d[i + 2]), ink = new Uint8Array(n);
    const holes = edge.filter((i) => d[i + 3] < 16).length / edge.length;
    let ground = 'mixed', colour = null, count = 0;
    if (holes < 0.1) {
      const [, i] = usual(d, edge); colour = at(i);
      if (edge.filter((j) => apart(at(j), colour) < 0.05).length > 0.7 * edge.length) ground = 'solid';
    } else {
      ground = 'clear'; let l = w, r = 0, t = h, b = 0, area = 0; const rim = [];
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (d[(y * w + x) * 4 + 3] > 128) { area++; if (x < l) l = x; if (x > r) r = x; if (y < t) t = y; if (y > b) b = y; }
      const W = r - l + 1, H = b - t + 1, full = area / (W * H), disc = Math.abs(W / H - 1) < 0.04 && Math.abs(full / (Math.PI / 4) - 1) < 0.03;
      if (area && (full > 0.93 || disc)) {
        const solid = (x, y) => x >= 0 && y >= 0 && x < w && y < h && d[(y * w + x) * 4 + 3] > 128, e = Math.max(2, Math.round(W / 60));
        for (let y = t; y <= b; y++) for (let x = l; x <= r; x++) if (solid(x, y) && !(solid(x - e, y) && solid(x + e, y) && solid(x, y - e) && solid(x, y + e)) && solid(x - 1, y) && solid(x + 1, y) && solid(x, y - 1) && solid(x, y + 1)) rim.push((y * w + x) * 4);
        if (rim.length) { const [, i] = usual(d, rim), tone = at(i); let other = 0; for (let j = 0; j < n; j++) if (d[j * 4 + 3] > 128 && apart(at(j * 4), tone) > 0.08) other++;
          if (rim.filter((j) => apart(at(j), tone) < 0.05).length > 0.8 * rim.length && other > 0.01 * area && other < 0.8 * area) { ground = 'plate'; colour = tone; } }
      }
    }
    let least = 1, most = 0, sum = 0; const tones = [];
    for (let j = 0; j < n; j++) { const i = j * 4, a = d[i + 3], p = a > 96 ? at(i) : null;
      if (p && (colour ? apart(p, colour) > 0.08 : true)) { ink[j] = 1; count++; }
      if (p && a > 200) { tones.push(p[0]); sum += p[0]; } }
    tones.sort((a, b) => a - b); if (tones.length) { least = tones[Math.floor(tones.length * 0.005)]; most = tones[Math.min(tones.length - 1, Math.floor(tones.length * 0.995))]; }
    const rule = most - least < 0.2 ? (colour && ground === 'solid' ? {by: 'colour', colour} : {by: 'all'}) : {by: 'tone', middle: (least + most) / 2};
    if (rule.by === 'colour') { const far = []; for (let j = 0; j < n; j++) if (ink[j]) far.push(apart(at(j * 4), colour)); far.sort((a, b) => a - b); rule.half = (far[Math.floor(far.length * 0.9)] || 0.1) / 2; }
    return {w, h, ink, count, ground, colour, rule, pale: ground === 'clear' && tones.length > 0 && sum / tones.length > 0.85};
  };

  // One colour: the darker half becomes ink. A drawing in one tone becomes ink as a whole.
  const inked = (c, rule) => { const d = pixels(c), out = new Uint8Array(c.width * c.height);
    for (let j = 0; j < out.length; j++) { const i = j * 4, a = d[i + 3] / 255, over = (v) => Math.round(v * a + 255 * (1 - a));
      out[j] = rule.by === 'all' ? a > 0.5 : rule.by === 'tone' ? lab(over(d[i]), over(d[i + 1]), over(d[i + 2]))[0] < rule.middle : a > 0.5 && apart(lab(d[i], d[i + 1], d[i + 2]), rule.colour) > rule.half; }
    return out; };
  const stencil = (mask, w, h, dark, light) => { const c = board(w, h), g = pen(c), m = g.createImageData(w, h); for (let j = 0; j < mask.length; j++) { const p = mask[j] ? dark : light; m.data.set([p[0], p[1], p[2], 255], j * 4); } g.putImageData(m, 0, 0); return c; };
  const shrink = (c, w, h) => { const s = board(w, h), g = pen(s); g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, s.width, s.height); return s; };
  const INK = [22, 22, 22], PAPER = [255, 255, 255];
  const oneColour = (c, rule, w, h, swapped) => shrink(stencil(inked(c, rule), c.width, c.height, swapped ? PAPER : INK, swapped ? INK : PAPER), w, h);
  const grey = (c) => { const out = board(c.width, c.height), g = pen(out), d = pixels(c), m = g.createImageData(c.width, c.height);
    for (let i = 0; i < d.length; i += 4) { const y = lab(d[i], d[i + 1], d[i + 2])[0] ** 3, v = Math.round(255 * (y <= 0.0031308 ? y * 12.92 : 1.055 * y ** (1 / 2.4) - 0.055)); m.data[i] = m.data[i + 1] = m.data[i + 2] = v; m.data[i + 3] = d[i + 3]; }
    g.putImageData(m, 0, 0); return out; };
  const on = (c, colour, pad = 0) => { const s = board(c.width + pad * 2, c.height + pad * 2), g = pen(s); g.fillStyle = colour; g.fillRect(0, 0, s.width, s.height); g.drawImage(c, pad, pad); return s; };
  const squint = (c, colour, room = 0) => { const w = c.width, h = c.height, b = Math.sqrt(w * h) * 0.016, m = Math.ceil(b * 3), big = board(w + 2 * m, h + 2 * m), g = pen(big); g.fillStyle = colour; g.fillRect(0, 0, big.width, big.height);
    if (!room) for (const [sx, sw, dx, dw] of [[0, 1, 0, m], [w - 1, 1, m + w, m], [0, w, m, w]]) for (const [sy, sh, dy, dh] of [[0, 1, 0, m], [h - 1, 1, m + h, m], [0, h, m, h]]) g.drawImage(c, sx, sy, sw, sh, dx, dy, dw, dh); else g.drawImage(c, m, m);
    const s = board(w + 2 * room, h + 2 * room), q = pen(s); q.fillStyle = colour; q.fillRect(0, 0, s.width, s.height); q.filter = `blur(${b}px)`; q.drawImage(big, room - m, room - m); return s; };

  // Areas that hang together. Ink also over corners, ground only over sides.
  const areas = (mask, w, h, value, repeat = false) => { const mark = new Int32Array(mask.length), sizes = [0], stack = [];
    for (let s = 0; s < mask.length; s++) { if (mask[s] !== value || mark[s]) continue; const id = sizes.length; let size = 0; mark[s] = id; stack.push(s);
      while (stack.length) { const p = stack.pop(), x = p % w, y = (p - x) / w; size++;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
          if (!value && dx && dy) continue;
          let X = x + dx, Y = y + dy;
          if (repeat) { X = (X + w) % w; Y = (Y + h) % h; }
          else if (X < 0 || Y < 0 || X >= w || Y >= h) continue;
          const q = Y * w + X;
          if (mask[q] === value && !mark[q]) { mark[q] = id; stack.push(q); }
        }
      }
      sizes.push(size); }
    return {mark, sizes}; };

  // Look within one tile. Repeating a lone dot would always give straight rows.
  const rows = ({w, h, ink, count, ground}) => {
    if (!count || !['clear', 'solid'].includes(ground)) return null;
    // Use the colour-distance mask, including light fruit on a light ground.
    // Join fragments across the seam and average around a point on each shape.
    const {mark, sizes} = areas(ink, w, h, 1, true), spots = new Map();
    const delta = (x, span) => x - span * Math.round(x / span);
    sizes.forEach((size, id) => { if (size >= Math.max(24, count / 100)) spots.set(id, {size, x: 0, y: 0}); });
    if (spots.size < 4) return null;
    for (let i = 0; i < mark.length; i++) {
      const p = spots.get(mark[i]); if (!p) continue;
      const x = i % w, y = (i - x) / w;
      if (p.left === undefined) { p.left = x; p.top = y; }
      p.x += delta(x - p.left, w); p.y += delta(y - p.top, h);
    }
    for (const p of spots.values()) {
      p.x = (p.left + p.x / p.size + w) % w;
      p.y = (p.top + p.y / p.size + h) % h;
    }
    // Two neighbours alone do not make a row. Require the same spacing to
    // the next tile, in both directions, for four dominant shapes.
    const four = [...spots.values()].sort((a, b) => b.size - a.size).slice(0, 4);
    if (four[3].size >= four[0].size / 4 && four.reduce((n, p) => n + p.size, 0) >= count * 0.7) {
      const half = (d, span) => Math.abs(Math.abs(d) / span - 0.5) <= 0.04;
      const near = (d, span) => Math.abs(delta(d, span)) <= span * 0.04;
      const grid = four.every(p =>
        four.some(q => half(q.x - p.x, w) && near(q.y - p.y, h)) &&
        four.some(q => near(q.x - p.x, w) && half(q.y - p.y, h)));
      if (grid) return {shapes: 4, rows: 2};
    }
    if (spots.size < 6) return null;
    const bands = [], tolerance = Math.max(1, h * 0.01);
    for (const p of [...spots.values()].sort((a, b) => a.y - b.y)) {
      const last = bands[bands.length - 1];
      if (last && p.y - last[0].y <= tolerance) last.push(p); else bands.push([p]);
    }
    const lines = bands.filter((band) => {
      const xs = band.map((p) => p.x);
      return xs.length >= 3 && Math.max(...xs) - Math.min(...xs) >= w / 3;
    });
    const aligned = lines.flat();
    if (lines.length < 2 || aligned.reduce((n, p) => n + p.size, 0) < count * 0.7) return null;
    return {shapes: aligned.length, rows: lines.length};
  };

  // What is still apart at a small size, compared area by area with a large drawing of the same.
  const closing = async (it, rule, short) => {
    const k = Math.max(2, Math.round(256 / short)), small = Math.min(it.box[2], it.box[3]), w = Math.max(1, Math.round(it.box[2] / small * short)), h = Math.max(1, Math.round(it.box[3] / small * short)), W = w * k, H = h * k;
    if (Math.max(W, H) > 2600) return null;
    const large = inked(await draw(it, W, H), rule), little = inked(await draw(it, w, h), rule), out = {short, filled: 0, gone: 0, together: 0, open: 0, W, H, lost: new Uint8Array(W * H), areas: 0};
    for (const value of [1, 0]) {
      const a = areas(large, W, H, value), b = areas(little, w, h, value), meets = a.sizes.map(() => ({}));
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { if (little[y * w + x] !== value) continue; const n = {};
        for (let v = 0; v < k; v++) for (let u = 0; u < k; u++) { const id = a.mark[(y * k + v) * W + x * k + u]; if (id) n[id] = (n[id] || 0) + 1; }
        for (const id in n) if (n[id] >= 0.2 * k * k) meets[id][b.mark[y * w + x]] = (meets[id][b.mark[y * w + x]] || 0) + n[id]; }
      const home = {}, gone = new Set();
      a.sizes.forEach((size, id) => { if (!id || size < 52) return; out.areas++; const best = Object.entries(meets[id]).sort((p, q) => q[1] - p[1])[0]; if (!best) gone.add(id); else (home[best[0]] = home[best[0]] || []).push(id); });
      out[value ? 'gone' : 'filled'] += gone.size;
      for (const ids of Object.values(home)) if (ids.length > 1) out[value ? 'together' : 'open'] += ids.length - 1;
      for (let j = 0; j < a.mark.length; j++) if (gone.has(a.mark[j])) out.lost[j] = 1;
    }
    out.changed = out.filled + out.gone + out.together + out.open; return out;
  };

  const SIDES = ['left', 'right', 'top', 'bottom'];
  const listed = (l) => l.length > 1 ? l.slice(0, -1).join(', ') + ' and ' + l[l.length - 1] : l[0] || '';
  const where = (hits) => { const all = SIDES.reduce((n, s) => n + hits[s], 0) + hits.corners; if (hits.corners > 0.7 * all) return 'at the corners'; const l = SIDES.filter((s) => hits[s] > 0.1 * all); return l.length === 4 ? 'all around' : listed(l) || 'at the corners'; };
  const outside = (s, cx, cy, r) => { const hits = {left: 0, right: 0, top: 0, bottom: 0, corners: 0}; let n = 0, far = 0;
    for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) { if (!s.ink[y * s.w + x]) continue; const dx = x + 0.5 - cx, dy = y + 0.5 - cy, z = Math.hypot(dx, dy); if (z <= r + 1.5) continue; n++; far = Math.max(far, z);
      const a = Math.abs(dx), b = Math.abs(dy); if (Math.min(a, b) > 0.6 * Math.max(a, b)) hits.corners++; else hits[a > b ? dx < 0 ? 'left' : 'right' : dy < 0 ? 'top' : 'bottom']++; }
    return {share: n / (s.count || 1), where: where(hits), far}; };
  const extent = (s) => { let l = s.w, r = -1, t = s.h, b = -1; for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) if (s.ink[y * s.w + x]) { if (x < l) l = x; if (x > r) r = x; if (y < t) t = y; if (y > b) b = y; } return {l, t, w: r - l + 1, h: b - t + 1}; };

  // Drawn with room around it: does the drawing itself go on past its frame?
  const wide = async (it, side) => { const [x, y, w, h] = it.box, k = side / Math.min(w, h), tw = Math.round(w * k / 4) * 4, th = Math.round(h * k / 4) * 4; if (Math.max(tw, th) > 2600) return null;
    const c = await draw(it, tw * 1.5, th * 1.5, {box: [x - w / 4, y - h / 4, w * 1.5, h * 1.5]}), d = pixels(c), W = c.width, mx = tw / 4, my = th / 4; return {d, tw, th, mx, my, at: (px, py) => ((py + my) * W + px + mx) * 4}; };
  const around = (v) => [
    {name: 'right', other: 'left', long: v.th, deep: v.mx, out: (d, t) => v.at(v.tw + d, t), inn: (d, t) => v.at(v.tw - 1 - d, t), wrap: (d, t) => v.at(d, t)},
    {name: 'left', other: 'right', long: v.th, deep: v.mx, out: (d, t) => v.at(-1 - d, t), inn: (d, t) => v.at(d, t), wrap: (d, t) => v.at(v.tw - 1 - d, t)},
    {name: 'bottom', other: 'top', long: v.tw, deep: v.my, out: (d, t) => v.at(t, v.th + d), inn: (d, t) => v.at(t, v.th - 1 - d), wrap: (d, t) => v.at(t, d)},
    {name: 'top', other: 'bottom', long: v.tw, deep: v.my, out: (d, t) => v.at(t, -1 - d), inn: (d, t) => v.at(t, d), wrap: (d, t) => v.at(t, v.th - 1 - d)}];
  const gap = (d, i, j) => { const a = d[i + 3] / 255, b = d[j + 3] / 255; return Math.abs(d[i] * a - d[j] * b) + Math.abs(d[i + 1] * a - d[j + 1] * b) + Math.abs(d[i + 2] * a - d[j + 2] * b) + Math.abs(d[i + 3] - d[j + 3]); };

  const frame = async (it, s) => { if (it.img || s.ground === 'mixed') return null; const v = await wide(it, 320); if (!v) return null;
    const ink = (i) => v.d[i + 3] > 96 && (!s.colour || apart(lab(v.d[i], v.d[i + 1], v.d[i + 2]), s.colour) > 0.08); let cut = 0, inside = 0; const sides = [];
    for (let y = 0; y < v.th; y++) for (let x = 0; x < v.tw; x++) if (ink(v.at(x, y))) inside++;
    for (const e of around(v)) { let n = 0; for (let t = 0; t < e.long; t++) { if (!ink(e.inn(1, t))) continue; for (let d = 0; d < e.deep && ink(e.out(d, t)); d++) n++; } if (n > 0.004 * inside) sides.push(e.name); cut += n; }
    return {share: cut / (cut + inside || 1), sides: listed(sides), any: sides.length > 0}; };

  const joints = async (it) => {
    const found = []; let v = null;
    if (it.doc && (v = await wide(it, 240))) {
      const rim = []; for (let x = 0; x < v.tw; x++) rim.push(v.at(x, 1), v.at(x, v.th - 2)); for (let y = 0; y < v.th; y++) rim.push(v.at(1, y), v.at(v.tw - 2, y));
      const [, g] = usual(v.d, rim), motif = (i) => v.d[i + 3] > 60 && gap(v.d, i, g) > 60;
      for (const e of around(v)) { let area = 0, first = -1, last = 0;
        for (let t = 0; t < e.long; t++) { const o = e.out(2, t); if (!motif(o) || gap(v.d, o, e.inn(2, t)) > 120) continue;
          let near = 999; for (let s = -2; s <= 2; s++) if (t + s >= 0 && t + s < e.long) near = Math.min(near, gap(v.d, o, e.wrap(2, t + s))); if (near <= 60) continue;
          if (first < 0) first = t; last = t; for (let d = 0; d < e.deep && motif(e.out(d, t)); d++) if (gap(v.d, e.out(d, t), e.wrap(d, t)) > 60) area++; }
        const share = area / (v.tw * v.th); if (share > 0.0005) found.push({side: e.name, other: e.other, share, certain: share >= 0.004, middle: (first + last) / 2 / e.long}); }
    }
    const k = 240 / Math.min(it.box[2], it.box[3]), c = await draw(it, Math.min(it.box[2] * k, 1200), Math.min(it.box[3] * k, 1200)), d = pixels(c), w = c.width, h = c.height, tone = new Float32Array(w * h);
    for (let j = 0; j < tone.length; j++) { const i = j * 4, a = d[i + 3] / 255; tone[j] = lab(...[0, 1, 2].map((q) => Math.round(d[i + q] * a + 255 * (1 - a))))[0] * 100; }
    for (const [long, across, at, name, other] of [[w, h, (p, t) => t * w + p, 'right', 'left'], [h, w, (p, t) => p * w + t, 'bottom', 'top']]) {
      const step = (p, q) => { let n = 0; for (let t = 0; t < across; t++) n += Math.abs(tone[at(p, t)] - tone[at(q, t)]); return n / across; }, inner = [];
      for (let p = 1; p < long; p++) inner.push(step(p - 1, p)); const edge = step(long - 1, 0), most = Math.max(...inner); inner.sort((a, b) => a - b);
      if (edge > 2 && edge > 3 * inner[Math.floor(inner.length * 0.95)] && edge > 1.3 * most && !found.some((f) => [name, other].includes(f.side))) found.push({side: name, other, soft: true, certain: false, middle: 0.5}); }
    return found.sort((a, b) => b.certain - a.certain || (b.share || 0) - (a.share || 0));
  };

  // The tile inside a <pattern>, as a drawing of its own. Null when its size or its looks depend on something else.
  const tiles = (doc) => [...doc.querySelectorAll('pattern')].map((p) => {
    const n = (a) => number(p.getAttribute(a)), view = (p.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
    const box = view.length === 4 ? view : p.getAttribute('patternUnits') === 'userSpaceOnUse' && !/objectBoundingBox/.test(p.getAttribute('patternContentUnits') || '') ? [n('x'), n('y'), n('width'), n('height')] : null;
    const styled = [...doc.querySelectorAll('style')].map((s) => s.textContent).join('\n');
    if (!box || !(box[2] > 0 && box[3] > 0) || !p.children.length || p.getAttribute('href') || p.getAttribute('xlink:href') || (!styled && p.querySelector('[class]'))) return null;
    const out = document.implementation.createDocument(NS, 'svg'), root = out.documentElement; root.setAttribute('viewBox', box.join(' '));
    const style = out.createElementNS(NS, 'style'), defs = out.createElementNS(NS, 'defs'), g = out.createElementNS(NS, 'g'); style.textContent = styled;
    doc.querySelectorAll('defs > *, svg > linearGradient, svg > radialGradient, symbol').forEach((e) => { if (e !== p && e.localName !== 'style') defs.append(out.importNode(e, true)); });
    for (const a of ['fill', 'stroke', 'stroke-width', 'style', 'class', 'opacity', 'stroke-linecap']) if (p.getAttribute(a)) g.setAttribute(a, p.getAttribute(a));
    for (const e of p.childNodes) g.append(out.importNode(e, true)); root.append(style, defs, g);
    return {id: p.id, doc: out, box, share: Math.max(box[2], box[3])};
  });

  // For finish(): only numbers.
  const measure = async (jobs) => { const out = [];
    for (const job of jobs) { try {
      if (job.what === 'inline') { for (const t of tiles(new DOMParser().parseFromString(job.text, job.type))) if (t && await seen(t)) out.push({key: job.key, id: t.id, found: (await joints(t)).filter((f) => f.certain)}); continue; }
      const it = await open(job); if (!await seen(it)) continue;
      if (job.what === 'tile') { out.push({key: job.key, found: (await joints(it)).filter((f) => f.certain)}); continue; }
      if (job.what === 'frame') { const k = 320 / Math.min(it.box[2], it.box[3]), s = study(await draw(it, Math.min(it.box[2] * k, 2400), Math.min(it.box[3] * k, 2400))); const f = s.ground === 'clear' ? await frame(it, s) : null; out.push({key: job.key, share: f && f.any ? f.share : 0, sides: f && f.sides}); continue; }
      const {w, h, fit, cx, cy, r} = job, k = 300 / Math.max(w, h), scale = (fit === 'cover' ? Math.max : Math.min)(w / it.box[2], h / it.box[3]) * k, dw = it.box[2] * scale, dh = it.box[3] * scale;
      const s = study(await draw(it, dw, dh)); if (s.ground === 'mixed') continue;
      const o = outside(s, cx * k - (w * k - dw) / 2, cy * k - (h * k - dh) / 2, r * k); out.push({key: job.key, share: o.share, where: o.where});
    } catch (e) { out.push({key: job.key, failed: e.message}); } }
    return out; };
  const seen = async (it) => pixels(await draw(it, 60, 60)).some((v, i) => i % 4 === 3 && v > 16);

  return {board, pen, pixels, open, draw, study, inked, stencil, shrink, oneColour, grey, on, squint, closing, outside, extent, frame, joints, rows, tiles, measure, named, matching, listed, seen, INK, PAPER};
})();
"""

SHEET = r"""
async function sheet(job) {
  const L = Lab, FULL = 1176, GAP = 24, views = [], certain = [], worth = [], quiet = [], open = [...job.notes], page = document.body;
  const make = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  const row = (title, n) => { page.append(make('h2', '', title)); const r = make('section'); r.style.gridTemplateColumns = `repeat(${n}, 1fr)`; page.append(r); return r; };
  const panel = (r, label, c, {ground = '', line = false, tall = 0, note = '', view = label} = {}) => { const f = make('figure'), b = make('div', line ? 'bare' : ''); if (ground) b.style.background = ground; if (tall) b.style.height = tall + 'px';
    (Array.isArray(c) ? c : [c]).forEach((e) => b.append(e)); f.append(b, make('figcaption', '', label)); if (note) f.append(make('small', '', note)); r.append(f); if (view) views.push(view); return b; };
  const percent = (n) => n >= 0.01 ? Math.round(n * 100) + '%' : 'under 1%';
  const it = await L.open(job.main), kind = job.kind, short = Math.min(it.box[2], it.box[3]), ratio = it.box[2] / it.box[3];
  if (it.doc && !await L.seen(it)) throw new Error('there is nothing to see in it' + (it.doc.querySelector('symbol') ? '. It only holds symbols for use elsewhere' : ''));
  if (job.without && it.doc && !L.matching(it.doc, job.without).length) { const names = L.named(it.doc); throw new Error(`there is no part ${job.without} in it. ` + (names.length ? 'Parts with a name: ' + names.slice(0, 12).join(', ') : 'No part has an id. Use a selector such as "path:nth-of-type(2)"')); }
  const fit = (box, w, h) => { const k = Math.min(w / box[2], h / box[3]); return [Math.max(1, Math.round(box[2] * k)), Math.max(1, Math.round(box[3] * k))]; };
  const own = it.doc ? L.tiles(it.doc).filter(Boolean).sort((a, b) => b.share - a.share)[0] : null, tile = own || it;
  const s = L.study(await L.draw(it, ...fit(it.box, 900, 900))), back = s.pale ? '#1c1c1c' : '#fff', marks = kind === 'mark' || kind === 'icon';
  const drawn = async (x, w, h, more) => L.on(await L.draw(x, w, h, more), back);
  const one = async (x, w, h, swapped, rule = s.rule) => L.oneColour(await L.draw(x, w * 3, h * 3), rule, w, h, swapped);
  if (it.doc && it.doc.querySelector('animate,animateTransform,animateMotion,set') || /@keyframes/.test(job.main.svg || '')) open.push('how it moves. This is its first moment');
  if (/prefers-color-scheme/.test(job.main.svg || '')) open.push('its version for dark screens');

  const spread = (c, n, m, w, h) => { const o = L.board(w, h), g = L.pen(o); for (let y = 0; y < m; y++) for (let x = 0; x < n; x++) { const l = Math.round(x * w / n), t = Math.round(y * h / m); g.drawImage(c, l, t, Math.round((x + 1) * w / n) - l, Math.round((y + 1) * h / m) - t); } return o; };
  const many = async (n, w, h) => { const c = await drawn(tile, Math.round(w / n), Math.round(h / n)); return spread(c, n, n, c.width * n, c.height * n); };
  const repeated = async (first) => {
    const [w, h] = fit(tile.box, 376, 420), three = await many(3, w, h), sample = L.study(await L.draw(tile, ...fit(tile.box, 600, 600))), rule = sample.rule;
    const lines = L.rows(sample);
    if (lines) worth.push(`the centres of ${lines.shapes} separate shapes in one tile line up in ${lines.rows} nearly straight rows`);
    const flat = async (swapped) => { const c = await one(tile, Math.round(w / 3), Math.round(h / 3), swapped, rule); return spread(c, 3, 3, c.width * 3, c.height * 3); };
    if (first) { const r = row('The tile and its repeat', 3), [tw, th] = [Math.round(w / 3), Math.round(h / 3)];
      panel(r, 'one tile', await drawn(tile, tw * 2, th * 2), {tall: three.height, note: own ? 'taken from the pattern inside the file. Twice the scale' : 'twice the scale of the next one'}); panel(r, '3 by 3', three, {line: true}); panel(r, '3 by 3, squinted', L.squint(three, back), {line: true}); }
    const r = row(first ? 'Ink and ground' : 'Repeated', 3); panel(r, first ? 'grey' : '3 by 3', first ? L.grey(three) : three, {line: true});
    panel(r, 'one colour', await flat(false), {line: true, note: 'the darker half is ink'}); panel(r, 'ink and ground swapped', await flat(true), {line: true, note: 'the gaps, seen as shapes', view: 'swapped'});
    const found = await L.joints(tile);
    for (const f of found) { if (f.soft) worth.push(`the ${f.side} and ${f.other} edges differ much more than any two neighbours inside the tile`);
      else (f.certain ? certain : worth).push(`a shape runs over the ${f.side} edge of the tile and does not go on at the ${f.other}`); }
    if (!found.length) quiet.push('joints that do not meet');
    else { const f = found[0], z = 376, sideways = ['left', 'right'].includes(f.side), k = z / (0.6 * Math.min(tile.box[2], tile.box[3])), W = Math.round(tile.box[2] * k), H = Math.round(tile.box[3] * k), c = await drawn(tile, W, H), o = L.board(z, z), g = L.pen(o);
      const X = sideways ? W : f.middle * W, Y = sideways ? f.middle * H : H; for (let y = -1; y < 3; y++) for (let x = -1; x < 3; x++) g.drawImage(c, Math.round(x * W - X + z / 2), Math.round(y * H - Y + z / 2));
      g.fillStyle = '#d3322a'; if (sideways) { g.fillRect(z / 2 - 1, 0, 2, 26); g.fillRect(z / 2 - 1, z - 26, 2, 26); } else { g.fillRect(0, z / 2 - 1, 26, 2); g.fillRect(z - 26, z / 2 - 1, 26, 2); }
      panel(row('The joint', 3), 'where it does not meet, enlarged', o, {line: true, note: 'the joint runs between the red lines', view: 'the joint enlarged'}); }
  };

  // Give the requested size or ground a separate view. Keep the ordinary sheet for comparison.
  if (job.at || job.on) {
    const x = kind === 'pattern' ? tile : it, ground = job.on || back, box = x.box;
    const [w, h] = job.at ? box.slice(2).map((v) => Math.round(v * job.at / Math.min(box[2], box[3]))) : fit(box, 360, 420);
    const size = job.at ? `${job.at} px${w > h ? ' high' : w < h ? ' wide' : ''}` : '';
    const label = [size, job.on && 'on ' + job.on].filter(Boolean).join(' ');
    if (Math.max(w, h) > 1140) open.push(`real size at ${label}. The long side does not fit on this sheet`);
    else {
      const c = L.on(await L.draw(x, w, h), ground);
      if (job.at) {
        const k = Math.floor(Math.min(540 / w, 300 / h)), r = row('Real size', k > 1 ? 2 : 1), tall = k > 1 ? h * k + 50 : 0;
        panel(r, label, c, {ground, tall, note: `${w} by ${h} px`});
        if (k > 1) {
          const zoom = L.board(w * k, h * k), g = L.pen(zoom);
          g.imageSmoothingEnabled = false; g.drawImage(c, 0, 0, zoom.width, zoom.height);
          panel(r, `every pixel enlarged ${k} times`, zoom, {ground, view: ''});
        }
      } else {
        const r = row('Background colour', 3);
        panel(r, label, c, {line: true}); panel(r, 'squinted', L.squint(c, ground), {line: true, view: ''});
        panel(r, 'grey', L.grey(c), {line: true, view: ''});
      }
    }
  }
  if (kind === 'pattern') await repeated(true);
  else {
    const [w, h] = marks ? fit(it.box, 312, 300) : fit(it.box, 376, 560), as = await drawn(it, w, h), bare = !marks, r = row('Shape and weight', 3);
    panel(r, 'as it is', as, {ground: back, line: bare, tall: marks ? h + 50 : 0, note: job.cropped || ''}); panel(r, 'squinted', L.squint(as, back, marks ? 20 : 0), {ground: back, line: bare, tall: marks ? h + 50 : 0, note: 'what is left of it from far away'}); panel(r, 'grey', L.grey(as), {ground: marks ? '#' + [0, 0, 0].map(() => s.pale ? '1c' : 'ff').join('') : '', line: bare, note: 'only light and dark'});
    if (marks) {
      const c = row('One colour', 3); panel(c, 'ink on paper', await one(it, w, h, false), {note: s.rule.by === 'tone' ? 'the darker half is ink' : 'every solid part is ink'}); panel(c, 'reversed', await one(it, w, h, true), {ground: '#161616'});
      const real = make('div', 'sizes'), wide = ratio > 1.4; if (ratio > 2.2) real.classList.add('stacked'); if (s.pale) real.classList.add('dark');
      const at = (n) => [Math.max(1, Math.round(it.box[2] / short * n)), Math.max(1, Math.round(it.box[3] / short * n))], unit = wide ? 'px high' : ratio < 0.7 ? 'px wide' : 'px';
      const long = at(64)[0] > 340, fits = [64, 32, 16].filter((n) => at(n)[0] <= (long ? 1140 : 340));
      for (const n of fits) { const f = make('span'); f.append(await drawn(it, ...at(n)), make('i', '', `${n}`)); real.append(f); }
      const results = []; for (const n of new Set([64, 32, 16, job.at].filter(Boolean))) {
        const f = await L.closing(it, s.rule, n); if (f) results.push(f);
        else if (n === job.at) open.push(`what closes up at ${n} ${unit}. It is too long for that`); }
      const all = L.listed(fits.map(String)); if (fits.length < 3) open.push(`its real size at ${fits.length ? '64 px' : 'any small height'}. It is too long for this sheet`);
      if (long && fits.length) panel(row('Real size', 1), `real size: ${all} ${unit}`, real, {ground: back, tall: 32 + fits.reduce((n, a) => n + a + 40, 0), view: `${all} px`});
      const z = row('Small', long ? 2 : 3), near = Math.max(1, Math.floor(Math.min(328 / at(32)[0], 300 / at(32)[1], 164 / at(16)[0], 150 / at(16)[1]))), big = async (n) => { const [a, b] = at(n), k = near * 32 / n, e = await drawn(it, a, b); e.style.cssText = `width:${a * k}px;height:${b * k}px;image-rendering:pixelated`; return e; }, tall = Math.max(ratio > 2.2 ? 262 : 0, 32 * Math.max(1, near) * at(32)[1] / 32 + 50);
      if (!long && fits.length) panel(z, `real size: ${all} ${unit}`, real, {ground: back, tall, view: `${all} px`}); panel(z, `32 ${unit}, every pixel enlarged`, await big(32), {ground: back, tall, view: ''}); panel(z, `16 ${unit}, every pixel enlarged`, await big(16), {ground: back, tall, view: 'pixels enlarged'});
      const last = results.find((f) => f.short === 16), worst = last && last.changed ? last : null;
      if (worst && worst.lost.some(Boolean)) { const m = L.inked(await L.draw(it, worst.W, worst.H), s.rule), o = L.board(worst.W, worst.H), g = L.pen(o), d = g.createImageData(worst.W, worst.H); for (let j = 0; j < m.length; j++) d.data.set(worst.lost[j] ? [211, 50, 42, 255] : m[j] ? [178, 178, 174, 255] : [255, 255, 255, 255], j * 4); g.putImageData(d, 0, 0);
        panel(c, `lost at 16 ${unit}, in red`, L.shrink(o, w, h), {note: 'filled in or gone, on the drawing in one colour', view: 'what is lost in red'}); }
      for (const f of results.filter((f) => f.changed).slice(job.at ? -4 : -2)) { const n = (k, a, b) => k ? [`${k} ${k > 1 ? b : a}`] : [];
        worth.push(`at ${f.short} ${unit} ` + L.listed([...n(f.filled, 'gap is filled in', 'gaps are filled in'), ...n(f.gone, 'part is gone', 'parts are gone'), ...n(f.together, 'part ran together with another', 'parts ran together with others'), ...n(f.open, 'dividing line broke', 'dividing lines broke')]) + `, of ${f.areas} separate areas at full size`); }
      if (!results.length) open.push('what closes up at small sizes. It is too long for that');
      else { const fine = results.filter((f) => !f.changed).map((f) => f.short); if (fine.length) quiet.push(`closing up at ${L.listed(fine)} ${unit}`); }

      // The square and the circle.
      const q = row('Cut to a square and a circle', 3), D = 220, k = D / short, [W, H] = [Math.round(it.box[2] * k), Math.round(it.box[3] * k)], full = await L.draw(it, W, H), around = s.colour && s.ground === 'solid' ? null : back;
      const window_ = (img, iw, ih, round) => { const o = L.board(376, 268), g = L.pen(o), cx = 188, cy = 134; g.fillStyle = back; g.fillRect(0, 0, 376, 268); g.globalAlpha = 0.16; g.drawImage(img, cx - iw / 2, cy - ih / 2, iw, ih); g.globalAlpha = 1; g.save(); g.beginPath(); round ? g.arc(cx, cy, D / 2, 0, 7) : g.rect(cx - D / 2, cy - D / 2, D, D); g.clip(); g.fillStyle = around || back; g.fillRect(0, 0, 376, 268); g.drawImage(img, cx - iw / 2, cy - ih / 2, iw, ih); g.restore(); g.strokeStyle = s.pale ? '#888' : '#9a9a95'; g.lineWidth = 1; g.beginPath(); round ? g.arc(cx, cy, D / 2, 0, 7) : g.rect(cx - D / 2 - 0.5, cy - D / 2 - 0.5, D + 1, D + 1); g.stroke(); return o; };
      const note = 'pale: what is cut away'; panel(q, 'in a square', window_(full, W, H, false), {line: true, note, view: 'square'}); panel(q, 'in a circle', window_(full, W, H, true), {line: true, note, view: 'circle'});
      const m = L.study(await L.draw(it, ...[it.box[2], it.box[3]].map((v) => v * Math.min(400 / short, 2400 / Math.max(it.box[2], it.box[3])))));
      if (m.ground === 'mixed') open.push('what a circle cuts off. Its ground is not one colour, so ink and ground cannot be told apart');
      else { const o = L.outside(m, m.w / 2, m.h / 2, Math.min(m.w, m.h) / 2), e = L.extent(m), cx = e.l + e.w / 2, cy = e.t + e.h / 2; let far = 1; for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) if (m.ink[y * m.w + x]) far = Math.max(far, Math.hypot(x + 0.5 - cx, y + 0.5 - cy));
        if (o.share >= 0.001) { certain.push(`a circle cuts off ${percent(o.share)} of the ink, ${o.where}` + (Math.abs(ratio - 1) > 0.03 ? ', when the short side fills it' : ''));
          const z2 = D / 2 * 0.94 / far, img = await L.draw(it, m.w * z2, m.h * z2), o2 = L.board(376, 268), g = L.pen(o2); g.fillStyle = back; g.fillRect(0, 0, 376, 268); if (m.ground === 'solid') { g.save(); g.beginPath(); g.arc(188, 134, D / 2, 0, 7); g.clip(); g.fillStyle = `rgb(${L.pixels(img).slice(0, 3).join()})`; g.fillRect(0, 0, 376, 268); } g.drawImage(img, 188 - cx * z2, 134 - cy * z2); if (m.ground === 'solid') g.restore(); g.strokeStyle = '#9a9a95'; g.beginPath(); g.arc(188, 134, D / 2, 0, 7); g.stroke();
          panel(q, 'all of it, inside the circle', o2, {line: true, note: `as large as it can be. It takes up ${percent(e.h / (far * 2))} of the height`, view: 'whole in a circle'}); }
        else quiet.push('ink cut off by a circle'); }
      const f = await L.frame(it, s); if (f && f.any && f.share >= 0.005) certain.push(`its own frame cuts off ${percent(f.share)} of the ink, ${f.sides}`); else if (f) quiet.push('ink cut off by its own frame');
    } else if (kind === 'poster') {
      const c = row('One colour, small, and cut', 3), side = 260, k = side / short; panel(c, 'ink on paper', await one(it, w, h, false), {line: true, note: 'the darker half is ink'});
      const [tw, th] = fit(it.box, 120, 160), box = L.board(376, h), g = L.pen(box); g.fillStyle = '#fff'; g.fillRect(0, 0, 376, h); g.drawImage(await drawn(it, tw, th), 188 - tw / 2, Math.max(0, h / 2 - th / 2)); panel(c, `thumbnail, ${tw} by ${th} px`, box, {line: true, note: 'real size, as in a list or a feed', view: 'thumbnail'});
      const cut = await drawn(it, it.box[2] * k, it.box[3] * k), both = L.board(376, h), b = L.pen(both), top = Math.max(0, (h - 260) / 2); b.fillStyle = '#fff'; b.fillRect(0, 0, 376, h); b.globalAlpha = 0.16; b.drawImage(cut, 188 - cut.width / 2, h / 2 - cut.height / 2); b.globalAlpha = 1; b.drawImage(cut, (cut.width - side) / 2, (cut.height - side) / 2, side, side, 188 - side / 2, top, side, side); panel(c, 'cut to a square', both, {line: true, note: 'pale: what is cut away', view: 'square'});
    } else {
      const c = row(job.phone ? 'On a phone, and small' : 'Small', 3); if (job.phone) { const p = await L.open(job.phone), [pw, ph] = fit(p.box, 376, 560), pc = await L.draw(p, pw, ph); panel(c, 'phone', L.on(pc, '#fff'), {ground: '#f6f6f4', note: job.phoneCropped || ''}); panel(c, 'phone, squinted', L.squint(pc, '#fff'), {ground: '#f6f6f4', view: ''}); }
      panel(c, `thumbnail, 160 px wide`, await drawn(it, 160, 160 / ratio), {note: 'real size, as in a preview', view: 'thumbnail'});
    }
    if (job.repeat) await repeated(false);
  }

  if (job.fold) { const r = row('As cloth', 3), w = 376, h = 420, across = kind === 'pattern' || job.repeat ? 5 : 1, tw = Math.round(w / across), th = Math.max(1, Math.round(tw * tile.box[3] / tile.box[2])), cloth = L.board(w * 2, h + 40), g = L.pen(cloth), c = await drawn(tile, tw, th);
    for (let y = 0; y < h + 40; y += th) for (let x = 0; x < w * 2; x += tw) g.drawImage(c, x, y); const flat = L.board(w, h); L.pen(flat).drawImage(cloth, 0, 0); panel(r, 'flat', flat, {line: true, view: ''});
    for (const [label, n] of [['in wide folds', 3], ['in narrow folds', 7]]) { const o = L.board(w, h), p = L.pen(o), P = w / n, long = h - 6; p.fillStyle = '#ececea'; p.fillRect(0, 0, w, h);
      for (let x = 0, u = 0; x < w; x++) { const turn = 2 * Math.PI * x / P, slope = 1.9 * Math.cos(turn), step = Math.hypot(1, slope), top = 8 * Math.sin(turn) - 10; // cloth is only ever squeezed, never stretched
        p.drawImage(cloth, u, 0, step, long, x, top, 1, long); if (slope < 0) { p.fillStyle = 'rgba(0,0,0,.13)'; p.fillRect(x, 0, 1, top + long); } u += step; }
      panel(r, label, o, {line: true, note: 'the darker strips turn away from you', view: n === 3 ? 'in folds' : ''}); } }
  if (job.turn) { const r = row('From four sides', 4), side = 276, [w, h] = fit(it.box, 228 / Math.SQRT2 * 1.2, 228 / Math.SQRT2 * 1.2), c = await drawn(it, w, h);
    for (const [i, label] of ['from the front', 'from the right', 'from the back', 'from the left'].entries()) { const o = L.board(side, side), g = L.pen(o); g.fillStyle = back; g.fillRect(0, 0, side, side); g.translate(side / 2, side / 2); g.rotate(i * Math.PI / 2); g.drawImage(c, -w / 2, -h / 2); panel(r, label, o, {line: true, view: i ? '' : 'four sides'}); } }
  if (job.without) { const r = row(`With and without ${job.without}`, 4), [w, h] = fit(it.box, 276, 400), less = job.less ? await L.open(job.less) : it, a = await drawn(it, w, h), b = await drawn(less, w, h, job.less ? {} : {without: job.without});
    panel(r, 'with', a, {line: true, view: ''}); panel(r, 'without', b, {line: true, view: `without ${job.without}`}); panel(r, 'with, squinted', L.squint(a, back), {line: true, view: ''}); panel(r, 'without, squinted', L.squint(b, back), {line: true, view: ''}); }
  if (job.beside) { const o = await L.open(job.beside), t = L.study(await L.draw(o, ...fit(o.box, 900, 900))), r = row('Two versions at the same size', 4), a = await drawn(it, ...fit(it.box, 276, 400)), b = await drawn(o, ...fit(o.box, 276, 400)), tall = Math.max(a.height, b.height);
    panel(r, job.main.name, a, {line: true, tall, view: ''}); panel(r, job.beside.name, b, {line: true, tall, view: `beside ${job.beside.name}`}); panel(r, 'squinted', L.squint(a, back), {line: true, tall, view: ''}); panel(r, 'squinted', L.squint(b, back), {line: true, tall, view: ''});
    if (marks) { const z = row('And small', 4); for (const x of [it, o]) { const real = make('div', 'sizes'); if (s.pale) real.classList.add('dark'); for (const n of [32, 16]) { const f = make('span'); f.append(await drawn(x, ...fit(x.box, n * Math.max(1, ratio), n)), make('i', '', `${n}`)); real.append(f); } panel(z, `${x.name}, 32 and 16 px`, real, {ground: back, view: ''}); } }
    if (Math.abs(o.box[2] / o.box[3] / ratio - 1) > 0.01) open.push('whether both are drawn equally large. Their frames have different proportions');
    else if (s.ground === 'mixed' || t.ground === 'mixed') open.push('whether both are drawn equally large. Ink and ground cannot be told apart');
    else { const p = L.extent(s), q = L.extent(t), wide = q.w / t.w / (p.w / s.w), high = q.h / t.h / (p.h / s.h), say = (v, less, more) => Math.abs(v - 1) > 0.03 ? [`${Math.round(Math.abs(v - 1) * 100)}% ${v < 1 ? less : more}`] : [], words = [...say(wide, 'narrower', 'wider'), ...say(high, 'lower', 'taller')];
      if (words.length) certain.push(`in the same frame, the ink of ${job.beside.name} is ${L.listed(words)} than that of ${job.main.name}`); else quiet.push('a difference in outer size between the two'); } }

  if (!certain.length && !worth.length && !quiet.length) open.push('anything by measuring. For a poster or a page this sheet is only for the eye');
  const facts = [...certain.map((t) => 'certain: ' + t), ...worth.map((t) => 'worth a look: ' + t), ...(quiet.length ? ['nothing found: ' + quiet.join('; ')] : []), ...open.map((t) => 'not checked: ' + t)];
  page.append(make('h2', '', 'Measured')); const list = make('ul'); facts.forEach((t) => { const l = make('li'), [k] = t.split(':'); l.append(make('b', '', k), document.createTextNode(t.slice(k.length + 1))); list.append(l); }); page.append(list);
  return {facts, views: [...new Set(views)]};
}
"""

STYLE = """*{margin:0;box-sizing:border-box}body{background:#ececea;color:#1b1b1a;font:14px/1.4 system-ui,sans-serif;padding:32px;width:1240px}
header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #1b1b1a;padding-bottom:10px}h1{font-size:22px;font-weight:600}
h2{font-size:14px;font-weight:600;margin:30px 0 10px}section{display:grid;gap:24px;align-items:start}figure{min-width:0}
figure>div{background:#fff;border:1px solid #cdcdc8;display:flex;align-items:center;justify-content:center;padding:24px 0;min-height:120px;overflow:hidden}
figure>div.bare{padding:0;min-height:0;border:0;background:none}figure>div.bare canvas{outline:1px solid #cdcdc8;outline-offset:-1px}
canvas{display:block;flex:none}figcaption{margin-top:7px;font-weight:600}small{display:block;color:#5d5d58;font-size:13px}
.sizes{display:flex;align-items:flex-end;gap:32px}.sizes.stacked{flex-direction:column;align-items:flex-start;gap:20px}.sizes span{display:block}.sizes i{display:block;font:12px/1 system-ui;color:#5d5d58;margin-top:8px}.sizes.dark i{color:#bbb}
ul{list-style:none;padding:0;font-size:15px}li{padding:7px 0;border-top:1px solid #cdcdc8}li b{display:inline-block;width:120px;font-weight:600}"""

QUESTIONS = {
    "mark": ["Squinted, is there still one shape, and could it belong to someone else?", "At 16 px, say what you see without thinking of the name. Is it what the full drawing shows?",
             "In one colour and in the circle, what is missing that the mark cannot do without?"],
    "icon": ["At 16 px, say what you see without reading its name. Is it what was meant?", "Squinted, does it weigh about as much as the icons it will stand next to?",
             "In one colour, is every part that carries the meaning still there?"],
    "poster": ["Squinted, what stands out first, second and third? Is that the order the reader needs?", "On the thumbnail, what is still understood, and is it the thing that matters most?",
               "In grey, does anything that matters sink into what is behind it?"],
    "pattern": ["In the repeat, which stripes, alleys or clumps appear that nobody drew?", "With ink and ground swapped, what shapes do the gaps make?",
                "Squinted, does it fall into an even tone or into spots, and which was meant?"],
    "page": ["Squinted, what stands out first? Is it what this person came for?", "In grey, which parts can no longer be told apart?", "On the phone, is the first thing still the first thing?"]}
ASKS = {"fold": "In the folds, which lines stay recognisable and which turn into something else?", "turn": "From each side, does it look upside down to the person who sits there?",
        "without": "Without the part, what does the design lose, and does something else become clearer?", "beside": "Cover one version, then the other. What does each say that the other does not?"}

CIRCLES = r"""
(() => [...document.images].filter((i) => i.naturalWidth && i.checkVisibility({opacityProperty: true, visibilityProperty: true})).map((i) => {
  const round = (e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect(), near = Math.min(r.width, r.height) / 2 - 0.5; if (Math.abs(r.width / r.height - 1) > 0.03 || s.transform !== 'none') return null;
    const all = ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomLeftRadius', 'borderBottomRightRadius'].every((k) => { const v = s[k].split(' ')[0]; return v.endsWith('%') ? parseFloat(v) >= 50 : parseFloat(v) >= near; });
    return all || /^circle\((?:50%|closest-side)?(?: at (?:50% 50%|center(?: center)?))?\)$/.test(s.clipPath) ? r : null; };
  let circle = round(i); for (let p = i.parentElement, n = 0; !circle && p && n < 2; p = p.parentElement, n++) if (/hidden|clip/.test(getComputedStyle(p).overflowX) || getComputedStyle(p).clipPath !== 'none') circle = round(p);
  if (!circle) return null; const s = getComputedStyle(i), r = i.getBoundingClientRect(), v = (k) => parseFloat(s[k]) || 0; if (!['fill', 'contain', 'cover'].includes(s.objectFit) || s.objectPosition !== '50% 50%') return null;
  const l = r.left + v('borderLeftWidth') + v('paddingLeft'), t = r.top + v('borderTopWidth') + v('paddingTop'), w = r.right - v('borderRightWidth') - v('paddingRight') - l, h = r.bottom - v('borderBottomWidth') - v('paddingBottom') - t;
  return {src: new URL(i.currentSrc || i.src, location.href).pathname, w, h, fit: s.objectFit, cx: circle.left + circle.width / 2 - l, cy: circle.top + circle.height / 2 - t, r: circle.width / 2};
}).filter(Boolean))()
"""
NO_WAY_OUT = """for (const k of ['RTCPeerConnection', 'webkitRTCPeerConnection', 'WebTransport']) try { Object.defineProperty(window, k, {value: undefined}); } catch {}
window.open = () => null; for (const k of ['WebSocket', 'Worker', 'SharedWorker']) window[k] = class extends EventTarget { constructor() { super(); this.readyState = 3; } send() {} close() {} postMessage() {} terminate() {} };
try { Object.defineProperty(navigator, 'serviceWorker', {value: undefined}); } catch {}"""  # these are not requests, so they cannot be held back one by one


class NotDrawn(Exception):
    """Says in plain words why there is no sheet."""


class Alone(render.Page):
    """A tab that can reach one place on this computer and nothing else.

    Every request is looked at first. Behind that, whatever gets past is sent to a proxy that does not exist."""

    def __enter__(self):
        super().__enter__()
        try:
            self.may, self.refused, self.session = (lambda url: False), [], None
            room = self.call("Target.createBrowserContext", proxyServer="http://127.0.0.1:9")["browserContextId"]
            target = self.call("Target.createTarget", url="about:blank", browserContextId=room)["targetId"]
            self.session = self.call("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
            for domain in ("Page", "Runtime", "Accessibility", "DOM", "Network"):
                self.call(domain + ".enable")
            self.call("Page.addScriptToEvaluateOnNewDocument", source=NO_WAY_OUT)
            self.call("Network.setBlockedURLs", urls=["ws://*", "wss://*"])
            self.call("Fetch.enable", patterns=[{"urlPattern": "*", "requestStage": "Request"}])
        except Exception:
            self.__exit__()
            raise
        return self

    def meddle(self, request):
        name, what = {"requestId": request["requestId"]}, request["request"]
        if what["url"].startswith(("data:", "blob:", "about:")) or what["method"] in ("GET", "HEAD") and self.may(what["url"]):
            return self.send("Fetch.continueRequest", **name)
        self.refused.append(what["url"])
        self.send("Fetch.failRequest", errorReason="BlockedByClient", **name)

    def bench(self, folder, body="", data=None):
        """An empty page of our own with the measuring tools in it."""
        path = os.path.join(folder, "sheet.html")
        with open(path, "w") as f:
            f.write(f"<!doctype html><meta charset=utf-8><style>{STYLE}</style>{body}<script type='application/json' id=job>"
                    f"{json.dumps(data).replace('<', chr(92) + 'u003c')}</script><script>{LAB}{SHEET}</script>")
        self.may = lambda url: url == "file://" + urllib.parse.quote(path)
        self.open("file://" + urllib.parse.quote(path), 1240)


class Folder(faults.Quietly):
    """Gives out what lies in one folder, some files perhaps with an earlier text. Notes what is missing."""

    def do_GET(self):
        path = urllib.parse.unquote(self.path.split("?")[0].split("#")[0]).lstrip("/")
        full, root = os.path.realpath(os.path.join(self.directory, path)), os.path.realpath(self.directory)
        if not (full + os.sep).startswith(root + os.sep) or (not os.path.exists(full) and path not in self.server.texts) or path in self.server.texts and self.server.texts[path] is None:
            if path != "favicon.ico":
                self.server.missing.append("/" + path)
            return self.send_error(404)
        if path in self.server.texts:
            body = self.server.texts[path].encode()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return None
        return super().do_GET()


@contextlib.contextmanager
def served(folder):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Folder, directory=folder))
    server.daemon_threads, server.texts, server.missing = True, {}, []
    server.home = f"http://127.0.0.1:{server.server_port}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()


def words_in(name):
    return set(re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", name).lower()))


def called(path):
    """The kind that a file name or its folder says, or ''."""
    name, folder = words_in(os.path.splitext(os.path.basename(path))[0]), words_in(os.path.basename(os.path.dirname(path)))
    if name & PEOPLE:
        return ""
    if name & WORDS["icon"] or folder & WORDS["icon"]:
        return "icon"
    return next((kind for kind in ("pattern", "poster", "mark") if name & WORDS[kind]), "mark" if folder & {"logo", "logos"} else "")


def says_it_repeats(path, text):
    about = " ".join(a or b for a, b in re.findall(r"<(?:title|desc)\b[^>]*>(.*?)</|<!--(.*?)-->", text[:5000], re.S))
    return bool(words_in(os.path.basename(path)) & {"tile", "seamless", "tileable"} or re.search(r"\b(?:seamless|tileable|repeating (?:tile|pattern)|pattern tile)\b", about, re.I))


def size_of(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    root = TAG.search(text)
    box = re.search(r"viewBox\s*=\s*[\"']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)", root.group()) if root else None
    if box:
        return float(box.group(1)), float(box.group(2))
    sides = [re.search(rf"\b{side}\s*=\s*[\"']([\d.]+)(?:px)?[\"']", root.group()) if root else None for side in ("width", "height")]
    return tuple(float(s.group(1)) for s in sides) if all(sides) else (0, 0)


def kind_of(path, text=""):
    """What this seems to be, and why, so that it can be put right."""
    if re.match(r"https?://", path) or re.search(r"\.html?$", path, re.I):
        return "page", "it is a page"
    said = called(path)
    if said == "icon" or not path.lower().endswith(".svg"):
        return (said, "from its name") if said else ("poster", "a picture whose name says nothing else")
    if said == "pattern" or says_it_repeats(path, text):
        return "pattern", "from its name" if said == "pattern" else "it says so inside"
    if said:
        return said, "from its name"
    wide, high = size_of(text)
    if 0 < max(wide, high) <= 64:
        return "icon", f"its frame is {wide:g} by {high:g}"
    ground = re.search(r"<rect\b[^>]*>", text)
    sides = [re.search(rf"\b{side}\s*=\s*[\"']([\d.]+%?)", ground.group()) if ground else None for side in ("width", "height")]
    filled = all(s and (s.group(1) == "100%" or s.group(1) in (f"{full:g}", f"{full:.0f}")) for s, full in zip(sides, (wide, high)))
    if min(wide, high) >= 400 and filled:
        return "poster", "large, with a ground to its edges"
    return "mark", "a drawing with nothing that says otherwise"


def carried(text, folder):
    """An SVG with the pictures and fonts that lie beside it put inside, and what it asks for that stays out."""
    out = []

    def inside(match):
        where = match.group(2)
        if where.startswith(("#", "data:")) or not where.strip():
            return match.group()
        full = os.path.realpath(os.path.join(folder, urllib.parse.unquote(where.split("?")[0].split("#")[0])))
        kind = mimetypes.guess_type(full)[0] or {"woff2": "font/woff2", "woff": "font/woff", "ttf": "font/ttf", "otf": "font/otf"}.get(full.split(".")[-1])
        if re.match(r"[a-z]+:|//", where, re.I) or not kind or not re.match(r"image/|font/", kind) or not full.startswith(os.path.realpath(folder) + os.sep) \
                or not os.path.isfile(full) or os.path.getsize(full) > BIG:
            out.append(where)
            return match.group()
        with open(full, "rb") as f:
            return f"{match.group(1)}data:{kind};base64,{base64.b64encode(f.read()).decode()}{match.group(3)}"

    text = re.sub(r"(<(?:image|feImage)\b[^>]*?\bhref\s*=\s*[\"'])([^\"']+)([\"'])", inside, text)
    text = re.sub(r"(\burl\(\s*[\"']?)([^\"')]+)([\"']?\s*\))", inside, text)
    out += [a or b for a, b in re.findall(r"@import\s+[\"']([^\"']+)|<(?:use|script)\b[^>]*?\bhref\s*=\s*[\"']([^#\"'][^\"']*)", text)]
    return text, out


def item(path):
    """A drawing or picture from a file, for the sheet. Returns it and what it asks for that was not loaded."""
    if os.path.getsize(path) > BIG:
        raise NotDrawn(f"{path} is larger than {BIG // 1_000_000} MB.")
    if path.lower().endswith(".svg"):
        with open(path, errors="replace") as f:
            text, left = carried(f.read(), os.path.dirname(os.path.realpath(path)))
        return {"name": os.path.basename(path), "svg": text}, left
    with open(path, "rb") as f:
        data = f.read()
    kind = mimetypes.guess_type(path)[0] or "image/png"
    return {"name": os.path.basename(path), "src": f"data:{kind};base64,{base64.b64encode(data).decode()}"}, []


HIDE = "((p) => { let f = []; try { f = [...document.querySelectorAll(p)]; } catch {} const o = document.getElementById(p.replace(/^#/, '')); if (o) f = [o]; f.forEach((e) => e.style.setProperty('visibility', 'hidden', 'important')); " \
       "f.forEach((e) => e.querySelectorAll('*').forEach((c) => c.style.setProperty('visibility', 'hidden', 'important'))); return f.length ? '' : [...document.querySelectorAll('body [id]')].map((e) => e.id).slice(0, 12).join(', ') || '-'; })"
ONLY = "(() => { const c = [...document.body.children].filter((e) => e.checkVisibility() && !['SCRIPT', 'STYLE'].includes(e.tagName)); if (c.length !== 1) return null; const r = c[0].getBoundingClientRect(); return r.width > 40 && r.height > 40 ? [r.left, r.top, r.width, r.height] : null; })()"
LONGEST = {1280: 1700, 390: 1200}


def photographed(page, address, width, folder, name, part="", poster=False):
    """A picture of a page as {name, src}, and a note if only its beginning is shown."""
    page.open(address, width)
    if part:
        others = page.run(HIDE + f"({json.dumps(part)})")
        if others:
            raise NotDrawn(f"there is no part {part} on the page." + (f" Parts with an id: {others}" if others != "-" else ""))
    page.grow(width)
    tall = page.run("Math.max(document.documentElement.scrollHeight, 1)")
    box = page.run(ONLY) if poster else None
    seen = min(tall, LONGEST[width])
    clip = {"x": box[0], "y": box[1], "width": box[2], "height": box[3], "scale": 1} if box else {"x": 0, "y": 0, "width": width, "height": max(seen, 200), "scale": 1}
    data = page.call("Page.captureScreenshot", format="png", clip=clip)["data"]
    return {"name": name, "src": "data:image/png;base64," + data}, f"the first {seen} of {tall} px" if not box and tall > seen else ""


def short_names(addresses, home=""):
    """Without anything after a question mark, which may be private."""
    names = []
    for a in addresses:
        a = a.split("?")[0].split("#")[0]
        a = a[len(home) - 1:] if home and a.startswith(home) else a
        if a and a not in names:
            names.append(a)
    return ", ".join(n if len(n) < 60 else "..." + n[-50:] for n in names[:3]) + (f" and {len(names) - 3} more" if len(names) > 3 else "")


def gather(page, what, kind, wanted, folder):
    """Everything the sheet needs, with every request it makes under control."""
    job = {"kind": kind, "notes": [], **{k: wanted[k] for k in ("repeat", "fold", "turn", "without")}}
    is_page = bool(re.match(r"https?://", what) or re.search(r"\.html?$", what, re.I))
    if not is_page:
        job["main"], left = item(what)
        if wanted["without"] and "svg" not in job["main"]:
            raise NotDrawn("a picture made of pixels has no parts to leave out. Give the SVG or the page.")
    else:
        poster = kind == "poster"

        def shoot(address):
            job["main"], job["cropped"] = photographed(page, address, 1280, folder, name_of(what), poster=poster)
            if kind == "page":
                job["phone"], job["phoneCropped"] = photographed(page, address, 390, folder, "phone")
            if wanted["without"]:
                job["less"], _ = photographed(page, address, 1280, folder, "without", wanted["without"], poster)

        if re.match(r"https?://", what):
            here = {"localhost", "127.0.0.1", "::1"}
            page.may = lambda url: re.match(r"https?://", url) and (urllib.parse.urlparse(url).hostname or "") in here
            shoot(what)
            left = [short_names([u]) for u in page.refused]
        else:
            with served(os.path.dirname(os.path.realpath(what))) as server:
                page.may = lambda url: url.startswith(server.home)
                shoot(server.home + urllib.parse.quote(os.path.basename(what)))
                left = page.refused + server.missing
    if wanted["beside"]:
        job["beside"], more = item(wanted["beside"])
        left = left + more
    if left:
        job["notes"].append(f"what these would change. They were not loaded, since they lie outside its own folder: {short_names(left)}")
    return job


def name_of(what):
    return os.path.basename(what.split("?")[0].rstrip("/")) or "page"


def keep(page, project, what):
    """The place for this sheet, beside the pictures that `look` takes. The oldest ones go."""
    shelf = os.path.join(project, "looks", "proof-" + (look.name_of(what, "/".join(os.path.realpath(what).split(os.sep)[-2:])) if os.path.exists(what) else look.name_of(what)))
    os.makedirs(shelf, exist_ok=True)
    rounds = sorted(f for f in os.listdir(shelf) if re.match(r"\d+-proof\.png$", f))
    for old in rounds[:-(KEPT - 1)]:
        os.remove(os.path.join(shelf, old))
    return os.path.join(shelf, f"{int(rounds[-1].split('-')[0]) + 1 if rounds else 1:03d}-proof.png")


def proof(what, kind="", repeat=False, fold=False, turn=False, without="", beside="", at=None, on=None):
    """The answer to `prodesign proof`. Returns (words, worked)."""
    said = "NOT DRAWN. {}\nSay so to the user instead of describing how it looks."
    if at is not None:
        if not re.fullmatch(r"[0-9]{1,3}", str(at)) or not 1 <= int(at) <= 256:
            return said.format("--at takes a whole number of pixels from 1 to 256 for the short side."), False
        at = int(at)
    if on is not None and not re.fullmatch(r"#(?:[a-fA-F0-9]{3}){1,2}", on):
        return said.format("--on takes a colour such as '#1F3B3A' or '#fff'."), False
    if re.match(r"(?:localhost|127\.0\.0\.1)(?::|/|$)", what) and not os.path.exists(what):
        what = "http://" + what
    if re.match(r"https?://", what):
        if (urllib.parse.urlparse(what).hostname or "") not in ("localhost", "127.0.0.1", "::1"):
            return said.format("Only files and pages on this computer are opened."), False
    for path in [p for p in (what, beside) if p and not re.match(r"https?://", p)]:
        if not os.path.isfile(path) or not re.search(r"\.(?:svg|html?)$|" + PICTURE.pattern, path, re.I):
            return said.format(f"There is no file {path} that is an SVG, a picture (PNG, JPG, WebP, GIF) or an HTML page."), False
    if beside and re.search(r"\.html?$|^https?:", beside + " " + what, re.I) and not re.search(r"\.(?:svg|png|jpe?g|webp|gif)$", beside, re.I):
        return said.format("--beside takes an SVG or a picture."), False
    guess, why = kind_of(what, open(what, errors="replace").read() if what.lower().endswith(".svg") else "")
    is_page = guess == "page"
    kind = kind or guess
    if kind == "page" and not is_page or is_page and kind not in ("page", "poster"):
        return said.format("A page can be shown --as page or --as poster. For a drawing on it, give the drawing's own file." if is_page else "Only an HTML file or an address can be shown --as page."), False
    wanted = {"repeat": repeat, "fold": fold, "turn": turn, "without": without, "beside": beside}
    try:
        with tempfile.TemporaryDirectory() as folder, Alone() as page:
            job = gather(page, what, kind, wanted, folder)
            job.update(at=at, on=on)
            title = name_of(what).replace("&", "&amp;").replace("<", "&lt;")
            page.bench(folder, f"<header><h1>{title}</h1><span>as {'an' if kind == 'icon' else 'a'} {kind}</span></header>", job)
            result = page.run("sheet(JSON.parse(document.getElementById('job').textContent)).then((r) => r, (e) => ({failed: e.message || String(e)}))")
            if result.get("failed"):
                raise NotDrawn(result["failed"][0].upper() + result["failed"][1:] + ".")
            project = store.create(os.getcwd())
            store.protect(project)
            path = keep(page, project, what)
            page.grow(1240, least=0)
            page.picture(path)
    except (NotDrawn, render.CannotOpen, OSError) as error:
        return said.format(str(error)[0].upper() + str(error)[1:]), False
    asks = [ASKS[k] for k in ("beside", "without", "turn", "fold") if wanted[k]][:2]
    asks = (QUESTIONS[kind][:3 - len(asks)] + asks) if kind != "pattern" or not fold else QUESTIONS[kind][:2] + asks[:1]
    return "\n".join([f"PROOF of {what}, as {'an' if kind == 'icon' else 'a'} {kind}" + (f" ({why}). If it is something else: --as {'|'.join(k for k in KINDS if k != kind and (k == 'page') <= is_page)}" if kind == guess and not is_page else ""),
                      f"Open: {path}", "Views: " + ", ".join(result["views"]), "MEASURED", *[f"  {f}" for f in result["facts"][:11]],
                      "", "This says nothing about whether it is good. Open the picture and answer from it, also to the user:", *asks]), True


# When the agent wants to finish.

def rules_with(text, name):
    """Does a style sheet use this file as a background that repeats?"""
    for block in re.findall(r"\{([^{}]*)\}|style\s*=\s*\"([^\"]*)\"", text):
        block = block[0] or block[1]
        if re.search(r"\bbackground(?:-image)?\s*:[^;]*url\(\s*[\"']?(?:[^\"')]*/)?" + re.escape(name) + r"[\"']?\s*\)", block) and repeats(block):
            return True
    return False


def repeats(block):
    return not re.search(r"no-repeat|repeat-[xy]|\b(?:cover|contain|round|space)\b|100%|100v[wh]|\bmask|/\s*auto 100", block)


def inline_tiles(text):
    """Drawings written into a style sheet as repeating backgrounds."""
    found = []
    for block in re.finditer(r"\{[^{}]*?\bbackground(?:-image)?\s*:[^;{}]*?url\(\s*(\"|'|)data:image/svg\+xml([^,]*),(.*?)\1\s*\)([^}]*)\}", text, re.S):
        _, how, body, rest = block.groups()
        if not repeats(block.group()[:block.start(3) - block.start()] + rest):
            continue
        try:
            found.append(base64.b64decode(body).decode() if "base64" in how else urllib.parse.unquote(body))
        except ValueError:
            continue
    return found


def users_of(root, names, changed, seconds=2):
    """Pages and style sheets in the project that name one of these files. Looks for a moment only."""
    until, found = time.time() + seconds, {}
    for folder, folders, files in os.walk(root):
        folders[:] = [f for f in folders if f not in parts.SKIP_DIRS and not f.startswith(".")]
        for file in files:
            if time.time() > until or len(found) > 40:
                return found
            path = os.path.relpath(os.path.join(folder, file), root)
            if re.search(r"\.(?:html?|css|scss)$", file) and path not in changed and os.path.getsize(os.path.join(root, path)) < parts.MAX_BYTES:
                with open(os.path.join(root, path), errors="replace") as f:
                    text = f.read()
                if any(n in text for n in names):
                    found[path] = text
    return found


def circles(page, root, file, texts):
    """The marks that a page really shows in a circle, each with its place in it."""
    folder = os.path.dirname(file)
    with served(os.path.join(root, folder)) as server:
        server.texts = {os.path.relpath(f, folder or "."): t for f, t in texts.items() if not os.path.relpath(f, folder or ".").startswith("..")}
        page.may = lambda url: url.startswith(server.home)
        page.open(server.home + urllib.parse.quote(os.path.basename(file)), 1280)
        found = page.run(CIRCLES)
    jobs = {}  # each mark with its different places, in the order of the page
    for f in found:
        path = os.path.normpath(os.path.join(folder, urllib.parse.unquote(f["src"]).lstrip("/")))
        if called(path) in ("mark", "icon") and path.lower().endswith(".svg"):
            text = texts.get(path) if path in texts else None
            if path not in texts and os.path.isfile(os.path.join(root, path)):
                with open(os.path.join(root, path), errors="replace") as s:
                    text = s.read()
            if text:
                place = {**{k: v for k, v in f.items() if k != "src"}, "what": "circle", "svg": text}
                alike = [round(f[k] / f["r"], 2) for k in ("w", "h", "cx", "cy")] + [f["fit"]]
                jobs.setdefault(path, {}).setdefault(str(alike), place)
    return {path: list(places.values()) for path, places in jobs.items()}


def finish(work):
    drawings = {f: t for f, t in work.texts.items() if f.lower().endswith(".svg") and len(t) < parts.MAX_BYTES and "<svg" in t}
    sheets = {f: t for f, t in work.texts.items() if re.search(r"\.(?:html?|css|scss)$", f)}
    jobs = []  # each with its key, once as it is and once as it was

    def job(key, what, new, old, **more):
        if new and new != old:
            jobs.append({"key": [key, "now"], "what": what, "svg": new, "text": new, **more})
            if old:
                jobs.append({"key": [key, "before"], "what": what, "svg": old, "text": old, **more})

    around = users_of(work.root, [os.path.basename(f) for f in drawings], work.changed) if drawings else {}
    for file, text in {**around, **sheets}.items():
        for name in {os.path.basename(n) for n in re.findall(r"url\(\s*[\"']?([^\"')]+\.svg)[\"']?\s*\)", text)}:
            path = next((f for f in drawings if os.path.basename(f) == name), None)
            if not path and file in sheets and rules_with(text, name) and not rules_with(work.changed.get(file) or "", name):
                full = os.path.realpath(os.path.join(work.root, os.path.dirname(file), next(n for n in re.findall(r"url\(\s*[\"']?([^\"')]+\.svg)", text) if os.path.basename(n) == name)))
                if full.startswith(os.path.realpath(work.root) + os.sep) and os.path.isfile(full):
                    with open(full, errors="replace") as f:
                        job(os.path.relpath(full, os.path.realpath(work.root)), "tile", f.read(), "")
            elif path and rules_with(text, name):
                now_used = file in sheets and not rules_with(work.changed.get(file) or "", name)
                job(path, "tile", drawings[path], "" if now_used else work.changed.get(path) or "")
    for file, text in drawings.items():
        old = work.changed.get(file) or ""
        if "<pattern" in text:
            job(file, "inline", text, old, type="image/svg+xml")
        elif says_it_repeats(file, text) and not any(j["key"][0] == file for j in jobs):
            job(file, "tile", text, old)
        elif called(file) in ("mark", "icon"):
            job(file, "frame", text, old)
    for file, text in sheets.items():
        old = work.changed.get(file) or ""
        if "<pattern" in text and re.search(r"\.html?$", file):
            job(file, "inline", text, old, type="text/html")
        before = inline_tiles(old)
        jobs += [{"key": [file, "now"], "what": "tile", "svg": t} for t in inline_tiles(text) if t not in before]
    names = [os.path.basename(f) for f in drawings if called(f) in ("mark", "icon")]
    pages = [f for f in dict.fromkeys([*work.pages, *(f for f in around if re.search(r"\.html?$", f))])
             if re.search(r"<img\b[^>]*\.svg", work.texts.get(f) or around.get(f) or "") and (f in sheets or any(n in around.get(f, "") for n in names))][:2]
    if not render.browser() or not jobs and not pages:
        return []

    says, cut = [], {}
    with tempfile.TemporaryDirectory() as folder, Alone() as page:
        for file in pages:
            now = circles(page, work.root, file, {})
            if now:
                cut[file] = now, circles(page, work.root, file, work.changed) if work.changed.get(file) or file not in work.changed else {}
        for file, (now, was) in cut.items():
            for path, places in now.items():
                same = len(places) == len(was.get(path, []))  # then each place is compared with itself, otherwise with the worst one before
                for when, each in (("now", places), ("before", was.get(path, []))):
                    jobs += [{**place, "key": [f"{file}>{path}>{n if same or when == 'now' else 'any'}", when]} for n, place in enumerate(each[:MOST])]
        if not jobs:
            return []
        page.bench(folder)
        found = page.run(f"Lab.measure({json.dumps(jobs[:MOST * 4])})")
    before = {(f["key"][0], f.get("id", ""), e["side"]) for f in found if f["key"][1] == "before" for e in f.get("found", [])}
    shares, told = {}, set()
    for f in found:
        if f["key"][1] == "before" and "share" in f:
            shares[f["key"][0]] = max(f["share"], shares.get(f["key"][0], 0))
    for f in found:
        file, when = f["key"]
        if f.get("failed"):
            print(f"prodesign proof could not measure {file}: {f['failed']}", file=sys.stderr)
        if when == "before" or f.get("failed"):
            continue
        new = [e for e in f.get("found", []) if (file, f.get("id", ""), e["side"]) not in before]
        if new:
            part = f", pattern #{f['id']}" if f.get("id") else ""
            says.append((f"joint:{file}:{f.get('id', '')}", f"The tile in {file}{part} does not meet when it repeats: a shape runs over its {new[0]['side']} edge and does not go on "
                         f"at the {new[0]['other']}. Draw the same shape again one tile further, or move it inside. Then look: {store.command()} proof "
                         + (file if file.endswith(".svg") else "<the tile as an SVG file> --as pattern")))
        elif f.get("share", 0) >= 0.02 and max(shares.get(file, 0), shares.get(re.sub(r">\d+$", ">any", file), 0)) < 0.02:
            amount = f"{f['share'] * 100:.0f}% of the ink"
            if ">" in file:
                on, mark, _ = file.split(">")
                if (on, mark) in told:
                    continue
                told.add((on, mark))
                says.append((f"circle:{mark}", f"{on} shows {mark} in a circle, and the circle cuts off {amount}, {f['where']}. Make it smaller inside the circle, or use a version drawn for it. "
                             f"See it: {store.command()} proof {mark}"))
            else:
                says.append((f"frame:{file}", f"{file} is cut by its own frame: {amount} lies outside its viewBox, {f['sides']}. Move or shrink the drawing, or widen the viewBox. "
                             f"See it: {store.command()} proof {file}"))
    return says[:4]


def run(args):
    text, worked = proof(args.file, args.kind or "", args.repeat, args.fold, args.turn, args.without or "", args.beside or "", at=args.at, on=args.on)
    print(text)
    raise SystemExit(0 if worked else 2)


def add(commands):
    sheet = commands.add_parser("proof", help="one sheet that shows a mark, icon, poster, pattern or page squinted, grey, in one colour, small and cut")
    sheet.add_argument("file", help="an SVG, a picture, an HTML file, or the address of a page on this computer")
    sheet.add_argument("--as", dest="kind", choices=KINDS, help="what it is, if the file does not show it")
    sheet.add_argument("--at", metavar="PX", help="also show the short side at this many pixels (1 to 256)")
    sheet.add_argument("--on", metavar="HEX", help="also show the drawing with this colour behind it, e.g. '#1F3B3A'")
    sheet.add_argument("--repeat", action="store_true", help="3 by 3, and with ink and ground swapped")
    sheet.add_argument("--fold", action="store_true", help="hung in folds, for cloth")
    sheet.add_argument("--turn", action="store_true", help="from four sides, for things that lie flat")
    sheet.add_argument("--without", metavar="PART", help="with and without one part: a CSS selector or an id")
    sheet.add_argument("--beside", metavar="FILE", help="next to another version, at the same size")
    sheet.set_defaults(run=run)
