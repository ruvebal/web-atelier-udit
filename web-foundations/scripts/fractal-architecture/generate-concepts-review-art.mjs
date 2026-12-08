#!/usr/bin/env node
/*
 * Concept-review deck backgrounds.
 *   fei  → neoplastic family (Duijvestijn squared square · Mondrian Art Problem), Web Atelier dark roles
 *   feii → fractal "systems of interfaces" family (IFS component tree · L-system routes · Hénon dot matrix)
 *
 * Usage: node scripts/fractal-architecture/generate-concepts-review-art.mjs <fei|feii>
 *
 * Same release law as generate-pass-track-backgrounds-*.mjs: SVG + PNG are content-addressed in a
 * source release, copied byte-identically into the delivery folder, indexed append-only, and
 * receipted privately. A re-run with unchanged inputs writes no new bytes.
 */

import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { MINIMAL_PARTITION, mondrianArtSVG, squaredSquareSVG } from '../../docs/assets/js/neoplastic/neoplastic-svg.js';
import { DUIJVESTIJN_21, decodeBouwkamp, normalise, orient } from '../../docs/assets/js/neoplastic/neoplastic-grid.js';

const GENERATOR_VERSION = '1.1.0';
const RENDERER = 'concepts-review-art';
const SCRIPT = fileURLToPath(import.meta.url);
const WEB = resolve(dirname(SCRIPT), '../..');
const REPO = resolve(WEB, '..');
const GROUNDING = join(REPO, 'frontend-pedagogy/grounding/fractal-architecture');
const SKILLS = process.env.STUDIO_SKILLS_DIR || '/Users/ruvebal/src/.cursor/skills';
const BRAND = 'udit';
const AUTHORSHIP = { name: 'Ruvebal', email: 'ruvebal@crea-comm.net' };
const W = 1600;
const H = 900;

const deck = process.argv[2];
if (!['fei', 'feii'].includes(deck)) throw new Error('Usage: generate-concepts-review-art.mjs <fei|feii>');

// Per-family stacks vary the skill mix; the deck still ships exactly three design patterns.
const SKILL = {
  visualForger: { kind: 'skill', name: 'visual-forger', version: '1.3.0', path: 'visual-forger/SKILL.md' },
  neoplasticizer: { kind: 'skill', name: 'neoplasticizer', version: '1.0.0', path: 'neoplasticizer/SKILL.md' },
  fractalArchitect: { kind: 'agent+skill', name: 'fractal-architect', version: '1.3.2', path: 'fractal-architect/SKILL.md' },
  canvas25d: { kind: 'skill', name: 'canvas-25d-content-hero', version: '1.0.0', path: 'canvas-25d-content-hero/SKILL.md' },
  hexColor: { kind: 'skill', name: 'hex-color-tools', version: '1.0.0', path: 'hex-color-tools/SKILL.md' },
};

const DECKS = {
  fei: {
    delivery: join(WEB, 'docs/assets/images/neoplastic-concepts-review'),
    originals: join(REPO, 'frontend-pedagogy/fractal-architecture/originals/concepts-review-neoplastic'),
    stack: [SKILL.visualForger, SKILL.neoplasticizer],
  },
  feii: {
    delivery: join(WEB, 'docs/assets/images/fractal-concepts-review'),
    originals: join(REPO, 'frontend-pedagogy/fractal-architecture/originals/concepts-review-fractal'),
    stack: [SKILL.visualForger, SKILL.fractalArchitect],
  },
};

const sha256 = (value) => createHash('sha256').update(value).digest('hex');
const n2 = (value) => value.toFixed(2);

function uuidFromHash(value) {
  const hash = sha256(value);
  return `${hash.slice(0, 8)}-${hash.slice(8, 12)}-5${hash.slice(13, 16)}-${((Number.parseInt(hash.slice(16, 18), 16) & 0x3f) | 0x80).toString(16)}${hash.slice(18, 20)}-${hash.slice(20, 32)}`;
}

function writeImmutable(path, bytes) {
  if (existsSync(path)) {
    if (sha256(readFileSync(path)) !== sha256(bytes)) throw new Error(`Immutable asset collision: ${path}`);
    return;
  }
  writeFileSync(path, bytes);
}

function copyImmutable(source, destination) {
  if (existsSync(destination)) {
    if (sha256(readFileSync(source)) !== sha256(readFileSync(destination))) {
      throw new Error(`Immutable delivery collision: ${destination}`);
    }
    return;
  }
  copyFileSync(source, destination);
}

// Left-to-right veil: copy column stays quiet, the focal structure on the right stays vivid.
const FIELD_VEIL = [[0, 0.97], [0.4, 0.9], [0.62, 0.5], [0.8, 0.16], [1, 0.06]];
// Neoplastic planes stay flat (primaries never blend): the veil ends where the square begins.
const PLANE_VEIL = [[0, 0.97], [0.4, 0.9], [0.54, 0]];

function frame({ id, title, desc, ground, defs = '', body, veilStops = FIELD_VEIL }) {
  const veil = veilStops
    .map(([offset, opacity]) => `<stop offset="${offset}" stop-color="${ground}" stop-opacity="${opacity}"/>`)
    .join('');
  return `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-labelledby="title desc">
  <title id="title">${title}</title>
  <desc id="desc">${desc}</desc>
  <defs>
    <linearGradient id="${id}-veil" x1="0" x2="1">${veil}</linearGradient>${defs}
  </defs>
  <rect width="${W}" height="${H}" fill="${ground}"/>
  ${body}
  <rect width="${W}" height="${H}" fill="url(#${id}-veil)"/>
</svg>
`;
}

/* ------------------------------------------------------------------------------------------------
 * FE I · neoplastic family
 * ---------------------------------------------------------------------------------------------- */

// neoplasticizer §5 "Web Atelier (dark)" roles: the host's own neoplastic palette, not a second brand.
const WA_DARK = { red: '#ff7a59', yellow: '#f3c969', blue: '#54d6be', black: '#f7f2e8', white: '#050816', line: '#f7f2e8' };
// Complete inside the desktop crop of `auto 126%` / right center (canvas x 330–1600, y 93–807).
const SQUARE = { x: 870, y: 105, size: 690 };
const OEIS_A276523 = { 3: 2, 4: 4, 5: 4, 6: 5, 7: 5, 8: 6 };
const MONDRIAN_ART = JSON.parse(readFileSync(join(WEB, 'docs/assets/js/neoplastic/mondrian-art.json'), 'utf8'));

function assertSquaredSquare() {
  const tiles = decodeBouwkamp(DUIJVESTIJN_21);
  const sides = tiles.map((tile) => tile.w);
  const areaSum = sides.reduce((sum, side) => sum + side * side, 0);
  if (tiles.length !== 21 || new Set(sides).size !== 21 || areaSum !== 112 * 112) {
    throw new Error('Duijvestijn 21:112 identity failed: expected 21 distinct squares with Σs² = 112².');
  }
}

function assertMondrianSolution(n, rects) {
  const areas = rects.map(({ w, h }) => w * h);
  const shapes = new Set(rects.map(({ w, h }) => `${Math.min(w, h)}x${Math.max(w, h)}`));
  const defect = Math.max(...areas) - Math.min(...areas);
  if (areas.reduce((sum, area) => sum + area, 0) !== n * n || shapes.size !== rects.length || defect !== OEIS_A276523[n]) {
    throw new Error(`Mondrian Art n=${n}: solution is not an exact non-congruent dissection with OEIS defect ${OEIS_A276523[n]}.`);
  }
  return defect;
}

// The k internal edge coordinates per axis that carry the most edge length (unit square coords).
function longestEdges(rects, k) {
  const xs = new Map();
  const ys = new Map();
  const add = (map, coord, length) => {
    const key = Math.round(coord * 1e6) / 1e6;
    map.set(key, (map.get(key) || 0) + length);
  };
  for (const r of rects) {
    add(xs, r.x, r.h);
    add(xs, r.x + r.w, r.h);
    add(ys, r.y, r.w);
    add(ys, r.y + r.h, r.w);
  }
  const pick = (map) => [...map]
    .filter(([coord]) => coord > 1e-6 && coord < 1 - 1e-6)
    .sort((a, b) => b[1] - a[1] || a[0] - b[0])
    .slice(0, k)
    .map(([coord]) => coord);
  return { xs: pick(xs), ys: pick(ys) };
}

// Mondrian's lines run on to the frame: extend the dissection's main edges across the canvas.
function fieldLines({ xs, ys }) {
  const vertical = xs.map((x) => {
    const cx = n2(SQUARE.x + x * SQUARE.size);
    return `<line x1="${cx}" y1="0" x2="${cx}" y2="${H}"/>`;
  });
  const horizontal = ys.map((y) => {
    const cy = n2(SQUARE.y + y * SQUARE.size);
    return `<line x1="0" y1="${cy}" x2="${W}" y2="${cy}"/>`;
  });
  return `<g stroke="${WA_DARK.line}" stroke-width="3" opacity="0.16">${[...vertical, ...horizontal].join('')}</g>`;
}

const placeSquare = (svg) => svg.replace('<svg ', `<svg x="${SQUARE.x}" y="${SQUARE.y}" width="${SQUARE.size}" height="${SQUARE.size}" `);

function renderSquaredSquare(variant, index) {
  const id = `cr-ss-${index + 1}`;
  const unit = normalise(DUIJVESTIJN_21).map((tile) => orient(tile, variant.orientation));
  const square = squaredSquareSVG({
    size: 1120,
    depth: variant.depth,
    splitAt: variant.splitAt,
    palette: WA_DARK,
    seed: variant.seed,
    orientation: variant.orientation,
    lineRatio: 0.022,
    lineMin: 1.2,
    lineMax: 14,
  });
  return frame({
    id,
    ground: WA_DARK.white,
    title: 'Squared-square field backdrop',
    desc: "A text-free orthogonal field: Duijvestijn's order-21 squared square in the Web Atelier neoplastic palette, white planes opening into the whole dissection, main edges running on to the frame.",
    body: `${fieldLines(longestEdges(unit, 2))}${placeSquare(square)}`,
    veilStops: PLANE_VEIL,
  });
}

function squareD4Transform(orientation) {
  const cx = SQUARE.x + SQUARE.size / 2;
  const cy = SQUARE.y + SQUARE.size / 2;
  const parts = [];
  // Match neoplastic-grid orient(): mirror in x first when o ≥ 4, then rotate clockwise.
  if (orientation >= 4) parts.push(`translate(${n2(cx)} ${n2(cy)}) scale(-1 1) translate(${n2(-cx)} ${n2(-cy)})`);
  const degrees = (orientation % 4) * 90;
  if (degrees) parts.push(`rotate(${degrees} ${n2(cx)} ${n2(cy)})`);
  return parts.join(' ');
}

function renderMondrianArt(variant, index) {
  const id = `cr-ma-${index + 1}`;
  const unit = variant.rects.map(({ x, y, w, h }) => orient({
    x: x / variant.n, y: y / variant.n, w: w / variant.n, h: h / variant.n,
  }, variant.orientation));
  const art = mondrianArtSVG(variant.n, variant.rects, { palette: WA_DARK, unit: 100, line: variant.line });
  const transform = squareD4Transform(variant.orientation);
  const placed = transform
    ? `<g transform="${transform}">${placeSquare(art)}</g>`
    : placeSquare(art);
  return frame({
    id,
    ground: WA_DARK.white,
    title: 'Mondrian Art Problem backdrop',
    desc: `A text-free optimal dissection of a ${variant.n} by ${variant.n} square into non-congruent rectangles, drawn as an orthogonal neoplastic field.`,
    body: `${fieldLines(longestEdges(unit, variant.edgeCount))}${placed}`,
    veilStops: PLANE_VEIL,
  });
}

const ROLE_CYCLES = [
  ['red', 'blue', 'yellow'],
  ['blue', 'yellow', 'red'],
  ['yellow', 'red', 'blue'],
  ['red', 'yellow', 'blue'],
];

function renderMinimalPartition(variant, index) {
  const id = `cr-mp-${index + 1}`;
  const roles = ROLE_CYCLES[variant.roleCycle];
  const unit = MINIMAL_PARTITION.map((p, k) => ({
    ...orient({ x: p.x / 3, y: p.y / 3, w: p.w / 3, h: p.h / 3 }, variant.orientation),
    role: roles[k],
  }));
  const paint = (originX, originY, size, line) => {
    const fills = unit.map((r) => {
      const x = originX + r.x * size;
      const y = originY + r.y * size;
      return `<rect x="${n2(x)}" y="${n2(y)}" width="${n2(r.w * size)}" height="${n2(r.h * size)}" fill="${WA_DARK[r.role]}"/>`;
    });
    const strokes = unit.map((r) => {
      const x = originX + r.x * size + line / 2;
      const y = originY + r.y * size + line / 2;
      return `<rect x="${n2(x)}" y="${n2(y)}" width="${n2(r.w * size - line)}" height="${n2(r.h * size - line)}"/>`;
    });
    return `${fills.join('')}<g fill="none" stroke="${WA_DARK.line}" stroke-width="${line}">${strokes.join('')}</g>`;
  };
  let body;
  if (variant.mode === 'lattice') {
    const cell = variant.cell;
    const gap = variant.gap;
    const tiles = [];
    for (let row = 0; row < variant.rows; row += 1) {
      for (let col = 0; col < variant.cols; col += 1) {
        const ox = 820 + col * (cell + gap);
        const oy = 80 + row * (cell + gap);
        tiles.push(paint(ox, oy, cell, Math.max(2, cell * 0.03)));
      }
    }
    body = `${fieldLines(longestEdges(unit, 2))}${tiles.join('')}`;
  } else {
    body = `${fieldLines(longestEdges(unit, 2))}${paint(SQUARE.x, SQUARE.y, SQUARE.size, variant.line)}`;
  }
  return frame({
    id,
    ground: WA_DARK.white,
    title: 'Minimal partition backdrop',
    desc: 'A text-free field from the unique Mondrian Art n = 3 optimum (defect 2): three non-congruent rectangles 2×2, 1×3 and 2×1, turned through D4 and recolored within the Web Atelier palette.',
    body,
    veilStops: PLANE_VEIL,
  });
}

const CITATIONS = {
  duijvestijn: {
    inline: '(Duijvestijn 1978)',
    chicago: 'Duijvestijn, A. J. W. 1978. "Simple Perfect Squared Square of Lowest Order." Journal of Combinatorial Theory, Series B 25 (2): 240–43. https://doi.org/10.1016/0095-8956(78)90041-2.',
  },
  oeis: {
    inline: '(OEIS Foundation Inc. 2016)',
    chicago: 'OEIS Foundation Inc. 2016. "A276523: Partition an n X n Square into Multiple Non-congruent Integer-Sided Rectangles." The On-Line Encyclopedia of Integer Sequences. Sequence by Ed Pegg Jr. Accessed December 8, 2026. https://oeis.org/A276523.',
  },
};

function neoplasticFamilies() {
  assertSquaredSquare();
  const mondrianPicks = [
    { n: 5, sol: 0, orientation: 0, line: 7, edgeCount: 2 },
    { n: 5, sol: 0, orientation: 3, line: 9, edgeCount: 3 },
    { n: 5, sol: 0, orientation: 6, line: 6, edgeCount: 2 },
    { n: 6, sol: 0, orientation: 0, line: 7, edgeCount: 3 },
    { n: 6, sol: 9, orientation: 2, line: 8, edgeCount: 2 },
    { n: 6, sol: 18, orientation: 5, line: 6, edgeCount: 3 },
    { n: 7, sol: 0, orientation: 1, line: 7, edgeCount: 3 },
    { n: 7, sol: 20, orientation: 4, line: 9, edgeCount: 2 },
    { n: 8, sol: 0, orientation: 0, line: 7, edgeCount: 3 },
    { n: 8, sol: 6, orientation: 7, line: 8, edgeCount: 2 },
  ].map((pick) => {
    const entry = MONDRIAN_ART.map[String(pick.n)];
    const rects = entry.solutions[pick.sol % entry.solutions.length];
    return {
      key: `n${pick.n}-s${pick.sol}-o${pick.orientation}`,
      n: pick.n,
      rects,
      orientation: pick.orientation,
      line: pick.line,
      edgeCount: pick.edgeCount,
      defect: assertMondrianSolution(pick.n, rects),
    };
  });
  const squaredVariants = [
    { key: 'flat-o0', orientation: 0, depth: 0, splitAt: 999, seed: 7 },
    { key: 'd1-o1', orientation: 1, depth: 1, splitAt: 300, seed: 20 },
    { key: 'd1-o2', orientation: 2, depth: 1, splitAt: 220, seed: 33 },
    { key: 'd2-o3', orientation: 3, depth: 2, splitAt: 240, seed: 46 },
    { key: 'd2-o4', orientation: 4, depth: 2, splitAt: 180, seed: 59 },
    { key: 'd1-o5', orientation: 5, depth: 1, splitAt: 260, seed: 72 },
    { key: 'd2-o6', orientation: 6, depth: 2, splitAt: 200, seed: 85 },
    { key: 'd0-o7', orientation: 7, depth: 0, splitAt: 999, seed: 98 },
  ];
  const minimalVariants = [
    { key: 'mark-o0', mode: 'mark', orientation: 0, roleCycle: 0, line: 10 },
    { key: 'mark-o2', mode: 'mark', orientation: 2, roleCycle: 1, line: 14 },
    { key: 'mark-o5', mode: 'mark', orientation: 5, roleCycle: 2, line: 8 },
    { key: 'mark-o7', mode: 'mark', orientation: 7, roleCycle: 3, line: 12 },
    { key: 'lat-2x3', mode: 'lattice', orientation: 1, roleCycle: 0, rows: 2, cols: 3, cell: 210, gap: 28 },
    { key: 'lat-3x2', mode: 'lattice', orientation: 3, roleCycle: 1, rows: 3, cols: 2, cell: 200, gap: 24 },
    { key: 'lat-2x2', mode: 'lattice', orientation: 4, roleCycle: 2, rows: 2, cols: 2, cell: 280, gap: 36 },
    { key: 'lat-3x3', mode: 'lattice', orientation: 6, roleCycle: 3, rows: 3, cols: 3, cell: 170, gap: 18 },
  ];
  return [
    {
      key: 'squared-square',
      stack: [SKILL.neoplasticizer, SKILL.visualForger],
      latex: '112^2 = \\sum_{i=1}^{21} s_i^2,\\quad s_i \\neq s_j \\ (i \\neq j)',
      fidelity_status: 'COMPUTED',
      formula: {
        title: "Duijvestijn's simple perfect squared square (order 21)",
        display: '112² = s₁² + s₂² + ⋯ + s₂₁²',
        basic_explanation: "Twenty-one squares, no two the same size, tile a 112 × 112 square with no gaps, so their areas sum to 112². Variants flip D4 orientation and how deep white planes open into the whole again — flat colour fields beside recursive openings.",
        citation: CITATIONS.duijvestijn,
      },
      evidence: {
        identity: 'decodeBouwkamp(DUIJVESTIJN_21): 21 distinct sides, Σs² = 12544 = 112² (asserted at generation; neoplasticizer verify-grounding.mjs exit 0)',
        bibliography: 'Crossref metadata for DOI 10.1016/0095-8956(78)90041-2 (title, journal, volume 25, issue 2, pages 240–243, 1978)',
        page_locator: 'open: no page-level check of the printed figure (neoplasticizer NP-01)',
      },
      variants: squaredVariants,
      render: renderSquaredSquare,
      figure: (v) => ({
        title: `Squared-square field, symmetry ${v.orientation + 1} of 8`,
        description: `Duijvestijn's 21 unequal squares under D4 orientation ${v.orientation}; ${v.depth === 0 ? 'flat neoplastic colour (no recursive opening)' : `white planes of side ≥ ${v.splitAt / 10}/112 open into the whole to depth ${v.depth}`}.`,
      }),
      params: (v) => ({ orientation: v.orientation, depth: v.depth, splitAt: v.splitAt, seed: v.seed }),
    },
    {
      key: 'mondrian-art',
      stack: [SKILL.neoplasticizer, SKILL.hexColor],
      latex: 'd(n) = \\min_{P}\\Bigl(\\max_{R \\in P} |R| - \\min_{R \\in P} |R|\\Bigr)',
      fidelity_status: 'COMPUTED',
      formula: {
        title: 'Mondrian Art Problem (least area defect)',
        display: 'd(n) = min (largest area − smallest area)',
        basic_explanation: 'Cut an n × n square into integer-sided rectangles, no two congruent, and keep a cut whose largest and smallest areas differ least. The backdrops draw distinct optimal cuts for n = 5–8 (defects 4, 5, 5, 6), each turned through D4 so the field does not repeat a single pose.',
        citation: CITATIONS.oeis,
      },
      evidence: {
        identity: 'every drawn solution re-checked at generation: exact cover of n², pairwise non-congruent, defect equals OEIS A276523 a(n)',
        bibliography: 'OEIS A276523 JSON record: name, data 2,4,4,5,5,6,… (offset 3), author Ed Pegg Jr, created 2016-11-15',
        page_locator: 'not applicable: database record',
      },
      variants: mondrianPicks,
      render: renderMondrianArt,
      figure: (v) => ({
        title: `Mondrian Art Problem, n = ${v.n}`,
        description: `An optimal split of a ${v.n} × ${v.n} square into ${v.rects.length} non-congruent rectangles (D4 orientation ${v.orientation}); largest minus smallest area = ${v.defect}.`,
      }),
      params: (v) => ({ n: v.n, rects: v.rects, orientation: v.orientation, line: v.line, defect: v.defect }),
    },
    {
      key: 'minimal-partition',
      stack: [SKILL.neoplasticizer, SKILL.canvas25d],
      latex: 'd(3) = 2\\quad (2\\times 2,\\ 1\\times 3,\\ 2\\times 1)',
      fidelity_status: 'COMPUTED',
      formula: {
        title: 'Minimal Mondrian partition (n = 3)',
        display: 'd(3) = 2 · rectangles 2×2, 1×3, 2×1',
        basic_explanation: 'The unique (up to symmetry) least-defect partition of a 3 × 3 square into three non-congruent integer rectangles — the studio favicon geometry. Backdrops either enlarge the mark or lattice it across the right field, cycling Web Atelier roles.',
        citation: CITATIONS.oeis,
      },
      evidence: {
        identity: 'MINIMAL_PARTITION areas 4, 3, 2 cover 9 with defect 2 = OEIS A276523 a(3); asserted unique up to D4 in neoplasticizer',
        bibliography: 'OEIS A276523 JSON record (same sequence as Mondrian Art Problem)',
        page_locator: 'not applicable: database record',
      },
      variants: minimalVariants,
      render: renderMinimalPartition,
      figure: (v) => ({
        title: v.mode === 'lattice' ? `Minimal partition lattice ${v.rows}×${v.cols}` : `Minimal partition mark, symmetry ${v.orientation + 1}`,
        description: v.mode === 'lattice'
          ? `A ${v.rows}×${v.cols} lattice of the n = 3 optimum (defect 2) under D4 orientation ${v.orientation}, role cycle ${v.roleCycle}.`
          : `The n = 3 optimum (areas 4, 3, 2) as a single mark under D4 orientation ${v.orientation}, role cycle ${v.roleCycle}.`,
      }),
      params: (v) => ({ ...v }),
    },
  ];
}

/* ------------------------------------------------------------------------------------------------
 * FE II · fractal "systems of interfaces" family
 * ---------------------------------------------------------------------------------------------- */

// Deck tokens only (concepts-review-deck.css :root) — no invented tertiary purple.
const UDIT = {
  background: '#0f172a',
  primary: '#3b82f6',
  accent: '#10b981',
  tertiary: '#94a3b8', // --muted-foreground
  muted: '#475569',
  border: '#334155',
  card: '#1e293b',
  foreground: '#f8fafc',
};

// Verified Sierpinski IFS maps (Hutchinson 1981 / Barnsley 1988), as in the pass-track IFS release.
const IFS_MAPS = [
  { a: 0.5, b: 0.0, c: 0.0, d: 0.5, e: 0.0, f: 0.0 },
  { a: 0.5, b: 0.0, c: 0.0, d: 0.5, e: 0.5, f: 0.0 },
  { a: 0.5, b: 0.0, c: 0.0, d: 0.5, e: 0.0, f: 0.5 },
];
const IFS_DEPTH = 6;
// Verified parametric L-system envelope (pass-track L-system release): held fixed, not decorative.
const LSYSTEM = { iterations: 7, R: 1.42, angleDeg: 27.0, base: 0.28 };
// Verified Hénon parameters and orbit budget (pass-track Hénon release).
const HENON = { a: 1.4, b: 0.3, iterations: 260000, warmup: 100, seed: [0.1, 0.1] };

function systemsDefs(id, pitch, glowB = UDIT.accent) {
  return `
    <pattern id="${id}-dots" width="${pitch}" height="${pitch}" patternUnits="userSpaceOnUse"><circle cx="${pitch / 2}" cy="${pitch / 2}" r="1.1" fill="${UDIT.primary}"/></pattern>
    <radialGradient id="${id}-glow-a" cx="76%" cy="40%" r="48%"><stop offset="0" stop-color="${UDIT.primary}" stop-opacity="0.24"/><stop offset="1" stop-color="${UDIT.background}" stop-opacity="0"/></radialGradient>
    <radialGradient id="${id}-glow-b" cx="90%" cy="84%" r="40%"><stop offset="0" stop-color="${glowB}" stop-opacity="0.2"/><stop offset="1" stop-color="${UDIT.background}" stop-opacity="0"/></radialGradient>`;
}

const systemsGround = (id) => `<rect width="${W}" height="${H}" fill="url(#${id}-glow-a)"/><rect width="${W}" height="${H}" fill="url(#${id}-glow-b)"/><rect width="${W}" height="${H}" fill="url(#${id}-dots)" opacity="0.18"/>`;

// Fit world-space bounds into a canvas box, preserving aspect; y is world-up.
function fitter(bounds, box) {
  const scale = Math.min(box.width / (bounds.xMax - bounds.xMin), box.height / (bounds.yMax - bounds.yMin));
  const ox = box.x + (box.width - (bounds.xMax - bounds.xMin) * scale) / 2;
  const oy = box.y + (box.height - (bounds.yMax - bounds.yMin) * scale) / 2;
  return ([x, y]) => [ox + (x - bounds.xMin) * scale, oy + (bounds.yMax - y) * scale];
}

function boundsOf(points) {
  const bounds = { xMin: Infinity, xMax: -Infinity, yMin: Infinity, yMax: -Infinity };
  for (const [x, y] of points) {
    bounds.xMin = Math.min(bounds.xMin, x);
    bounds.xMax = Math.max(bounds.xMax, x);
    bounds.yMin = Math.min(bounds.yMin, y);
    bounds.yMax = Math.max(bounds.yMax, y);
  }
  return bounds;
}

const composeAffine = (p, q) => ({
  a: p.a * q.a + p.b * q.c,
  b: p.a * q.b + p.b * q.d,
  c: p.c * q.a + p.d * q.c,
  d: p.c * q.b + p.d * q.d,
  e: p.a * q.e + p.b * q.f + p.e,
  f: p.c * q.e + p.d * q.f + p.f,
});
const applyAffine = (m, [x, y]) => [m.a * x + m.b * y + m.e, m.c * x + m.d * y + m.f];

// Address tree of the Hutchinson union: node "123" is w1∘w2∘w3 applied to the hull centroid.
function ifsTree() {
  const identity = { a: 1, b: 0, c: 0, d: 1, e: 0, f: 0 };
  const centroid = [1 / 3, 1 / 3];
  const nodes = [{ address: '', depth: 0, map: identity, point: centroid, parent: null }];
  for (let k = 0; k < nodes.length; k += 1) {
    const node = nodes[k];
    if (node.depth === IFS_DEPTH) continue;
    IFS_MAPS.forEach((map, i) => {
      const composed = composeAffine(node.map, map);
      nodes.push({ address: `${node.address}${i + 1}`, depth: node.depth + 1, map: composed, point: applyAffine(composed, centroid), parent: node });
    });
  }
  return nodes;
}

function renderIfsTree(variant, index) {
  const id = `cr-ifs-${index + 1}`;
  const nodes = ifsTree();
  const flipY = variant.corner === 'top' ? -1 : 1;
  const flipX = variant.mirrorX === false ? 1 : -1;
  const world = ([x, y]) => [flipX * x, flipY * y];
  const box = variant.box || { x: 860, y: 110, width: 690, height: 690 };
  const toCanvas = fitter(boundsOf(nodes.map((node) => world(node.point))), box);
  const at = (node) => toCanvas(world(node.point));
  const inIsland = (node) => node.address.startsWith(variant.island);
  const onFocus = (node) => variant.focus.startsWith(node.address);
  const focusStroke = variant.focusColor || UDIT.foreground;
  const edges = { base: [], island: [], focus: [] };
  for (const node of nodes) {
    if (!node.parent) continue;
    const [x1, y1] = at(node.parent);
    const [x2, y2] = at(node);
    const bucket = onFocus(node) ? edges.focus : inIsland(node) ? edges.island : edges.base;
    bucket.push(`M${n2(x1)} ${n2(y1)}L${n2(x2)} ${n2(y2)}`);
  }
  const circles = nodes.map((node) => {
    const [x, y] = at(node);
    const r = Math.max(1.5, 9 * 0.7 ** node.depth);
    const color = onFocus(node) ? focusStroke : inIsland(node) ? UDIT.accent : UDIT.primary;
    const leaf = node.depth === IFS_DEPTH;
    return leaf
      ? `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(r)}" fill="${color}" opacity="${inIsland(node) || onFocus(node) ? 0.95 : 0.6}"/>`
      : `<circle cx="${n2(x)}" cy="${n2(y)}" r="${n2(r)}" fill="${UDIT.background}" stroke="${color}" stroke-width="${n2(Math.max(1, 2.6 - node.depth * 0.35))}"/>`;
  });
  return frame({
    id,
    ground: UDIT.background,
    defs: systemsDefs(id, variant.pitch || 18, variant.glowB || UDIT.accent),
    title: 'IFS component-tree backdrop',
    desc: 'A text-free node-link tree of the Sierpinski IFS address hierarchy: every child is one contraction map applied to its parent; one subtree and one root-to-leaf path are highlighted.',
    body: `${systemsGround(id)}
  <path d="${edges.base.join('')}" fill="none" stroke="${UDIT.primary}" stroke-width="1.2" opacity="0.5"/>
  <path d="${edges.island.join('')}" fill="none" stroke="${UDIT.accent}" stroke-width="1.6" opacity="0.85"/>
  <path d="${edges.focus.join('')}" fill="none" stroke="${focusStroke}" stroke-width="3.2" stroke-linecap="round" opacity="0.95"/>
  <g>${circles.join('')}</g>`,
  });
}

// Direct walk of the verified production rule A(s) → F(s)[+A(s/R)][−A(s/R)]F(s)A(s/R).
function lsystemWalk() {
  const segments = [];
  const junctions = [];
  const radians = (deg) => (deg * Math.PI) / 180;
  const drawA = (x, y, heading, s, depth, route) => {
    if (depth <= 0 || s < LSYSTEM.base * 0.02) return;
    const x1 = x + s * Math.cos(radians(heading));
    const y1 = y + s * Math.sin(radians(heading));
    const x2 = x1 + s * Math.cos(radians(heading));
    const y2 = y1 + s * Math.sin(radians(heading));
    segments.push({ from: [x, y], to: [x1, y1], depth, route });
    junctions.push({ point: [x1, y1], depth, route });
    drawA(x1, y1, heading + LSYSTEM.angleDeg, s / LSYSTEM.R, depth - 1, `${route}L`);
    drawA(x1, y1, heading - LSYSTEM.angleDeg, s / LSYSTEM.R, depth - 1, `${route}R`);
    segments.push({ from: [x1, y1], to: [x2, y2], depth, route: `${route}C` });
    drawA(x2, y2, heading, s / LSYSTEM.R, depth - 1, `${route}C`);
  };
  drawA(0, 0, 90, LSYSTEM.base, LSYSTEM.iterations, '');
  return { segments, junctions };
}

function renderLsystemRoutes(variant, index) {
  const id = `cr-ls-${index + 1}`;
  const { segments, junctions } = lsystemWalk();
  const flipY = variant.growth === 'down' ? -1 : 1;
  const flipX = variant.mirrorX ? -1 : 1;
  const world = ([x, y]) => [flipX * x, flipY * y];
  const box = variant.box || { x: 870, y: 95, width: 690, height: 720 };
  const toCanvas = fitter(boundsOf(segments.flatMap((segment) => [world(segment.from), world(segment.to)])), box);
  // A segment lies on the highlighted route when its own route label is a prefix of the route.
  const onRoute = (label) => variant.route.startsWith(label);
  const byDepth = new Map();
  const routeSegments = [];
  for (const segment of segments) {
    const [x1, y1] = toCanvas(world(segment.from));
    const [x2, y2] = toCanvas(world(segment.to));
    const d = `M${n2(x1)} ${n2(y1)}L${n2(x2)} ${n2(y2)}`;
    if (onRoute(segment.route)) routeSegments.push(d);
    byDepth.set(segment.depth, `${byDepth.get(segment.depth) || ''}${d}`);
  }
  const branchStroke = variant.branchColor || UDIT.primary;
  const nodeFill = variant.nodeColor || UDIT.tertiary;
  const routeStroke = variant.routeColor || UDIT.accent;
  const branches = [...byDepth.entries()].map(([depth, d]) => {
    const width = Math.max(0.8, 6.4 * 0.74 ** (LSYSTEM.iterations - depth));
    return `<path d="${d}" fill="none" stroke="${branchStroke}" stroke-width="${n2(width)}" stroke-linecap="round" opacity="${n2(0.32 + 0.06 * depth)}"/>`;
  });
  const nodeSquares = junctions.map(({ point, depth }) => {
    const [x, y] = toCanvas(world(point));
    const side = Math.max(2, 7 * 0.8 ** (LSYSTEM.iterations - depth));
    return `M${n2(x - side / 2)} ${n2(y - side / 2)}h${n2(side)}v${n2(side)}h${n2(-side)}z`;
  });
  const routeNodes = junctions.filter(({ route }) => onRoute(route)).map(({ point }) => {
    const [x, y] = toCanvas(world(point));
    return `<circle cx="${n2(x)}" cy="${n2(y)}" r="6" fill="${UDIT.background}" stroke="${routeStroke}" stroke-width="2.4"/>`;
  });
  return frame({
    id,
    ground: UDIT.background,
    defs: systemsDefs(id, variant.pitch || 20, variant.glowB || UDIT.muted),
    title: 'L-system route backdrop',
    desc: 'A text-free route map drawn from the verified parametric L-system: branches as routes, junctions as nodes, one root-to-tip route highlighted.',
    body: `${systemsGround(id)}
  ${branches.join('')}
  <path d="${nodeSquares.join('')}" fill="${nodeFill}" opacity="0.55"/>
  <path d="${routeSegments.join('')}" fill="none" stroke="${routeStroke}" stroke-width="4.2" stroke-linecap="round" opacity="0.95"/>
  ${routeNodes.join('')}`,
  });
}

function henonOrbit() {
  let [x, y] = HENON.seed;
  const points = [];
  for (let i = 0; i < HENON.iterations; i += 1) {
    const nx = y + 1 - HENON.a * x * x;
    const ny = HENON.b * x;
    x = nx;
    y = ny;
    if (i >= HENON.warmup) points.push([x, y]);
  }
  return points;
}

function renderHenonMatrix(variant, index) {
  const id = `cr-henon-${index + 1}`;
  const turn = {
    0: ([x, y]) => [x, y],
    90: ([x, y]) => [-y, x],
    '-90': ([x, y]) => [y, -x],
    180: ([x, y]) => [-x, -y],
  }[variant.turn];
  const points = henonOrbit().map(turn);
  const toCanvas = fitter(boundsOf(points), variant.box);
  const p = variant.pitch;
  const bins = new Map();
  for (const point of points) {
    const [cx, cy] = toCanvas(point);
    const key = `${Math.floor(cx / p)},${Math.floor(cy / p)}`;
    bins.set(key, (bins.get(key) || 0) + 1);
  }
  const maxHits = Math.max(...bins.values());
  const bandColors = variant.bands || [UDIT.primary, UDIT.accent, UDIT.foreground];
  const bands = { low: [], mid: [], high: [] };
  for (const [key, hits] of bins) {
    const [col, row] = key.split(',').map(Number);
    const density = hits / maxHits;
    const r = Math.max(0.9, p * 0.46 * density ** 0.32);
    const cx = col * p + p / 2;
    const cy = row * p + p / 2;
    const band = density < 0.12 ? 'low' : density < 0.38 ? 'mid' : 'high';
    bands[band].push(`M${n2(cx - r)} ${n2(cy)}a${n2(r)} ${n2(r)} 0 1 0 ${n2(2 * r)} 0a${n2(r)} ${n2(r)} 0 1 0 ${n2(-2 * r)} 0z`);
  }
  return frame({
    id,
    ground: UDIT.background,
    defs: systemsDefs(id, p, variant.glowB || UDIT.border),
    title: 'Hénon dot-matrix backdrop',
    desc: 'A text-free dot-matrix rendering of the Hénon strange attractor (a = 1.4, b = 0.3): dot size follows how often the orbit visits each cell of a faint display grid.',
    body: `${systemsGround(id)}
  <path d="${bands.low.join('')}" fill="${bandColors[0]}" opacity="0.8"/>
  <path d="${bands.mid.join('')}" fill="${bandColors[1]}" opacity="0.9"/>
  <path d="${bands.high.join('')}" fill="${bandColors[2]}" opacity="0.95"/>`,
  });
}

// Formula records and citations are reused only from verified pass-track releases whose public
// citation contract still matches; Julia is left out (its locator needs re-checking first).
function verifiedFormula(releaseId, contractFile) {
  const manifest = JSON.parse(readFileSync(join(WEB, 'docs/assets/images/fractal-pass-track/caption-manifests', `${releaseId}.json`), 'utf8'));
  const contract = JSON.parse(readFileSync(join(GROUNDING, contractFile), 'utf8'));
  const record = manifest.formulae?.[0];
  if (!record || contract.formula_id !== record.uuid || contract.evaluator_safe !== true || contract.style !== 'chicago-author-date') {
    throw new Error(`Formula ${releaseId} does not match its citation contract ${contractFile}.`);
  }
  if (record.citation.inline !== contract.inline || record.citation.chicago !== contract.chicago) {
    throw new Error(`Citation drift between release ${releaseId} and ${contractFile}.`);
  }
  return { record, source_release: releaseId, contract: contractFile };
}

function fractalFamilies() {
  const formulaFrom = ({ record }) => ({
    title: record.title,
    display: record.display,
    basic_explanation: record.basic_explanation,
    citation: record.citation,
    mathml: record.mathml,
    uuid: record.uuid,
  });
  const ifs = verifiedFormula('59e1f47d86f1bd19', 'formula-citation-ifs.public.json');
  const lsystem = verifiedFormula('812eb1b06a6c1404', 'formula-citation-lsystem.public.json');
  const henon = verifiedFormula('039409afb094981f', 'formula-citation-henon.public.json');
  // The verified explanation ends with the pass-track's chaos-game method; this figure draws the address tree.
  const ifsMath = 'The attractor P is the unique set left invariant by the union of N contraction maps.';
  if (!ifs.record.basic_explanation.startsWith(ifsMath)) throw new Error('IFS explanation drifted from its verified record.');
  return [
    {
      key: 'ifs-component-tree',
      stack: [SKILL.fractalArchitect, SKILL.visualForger],
      latex: ifs.record.latex,
      fidelity_status: 'EXACT',
      // caption_rev enters the release id; bump when palette or caption contract changes.
      caption_rev: 3,
      formula: {
        ...formulaFrom(ifs),
        basic_explanation: `${ifsMath} Each node here applies one of the three verified half-scale maps to its parent, so six levels of addresses already trace the Sierpinski triangle.`,
      },
      evidence: { reused_from_release: ifs.source_release, citation_contract: ifs.contract },
      variants: [
        { key: 'island-2', corner: 'bottom', island: '2', focus: '213123', focusColor: UDIT.foreground },
        { key: 'island-3', corner: 'top', island: '3', focus: '321312', focusColor: UDIT.accent, glowB: UDIT.muted },
        { key: 'island-1', corner: 'bottom', island: '1', focus: '132213', focusColor: UDIT.tertiary, pitch: 22 },
        { key: 'island-23', corner: 'top', island: '23', focus: '231231', focusColor: UDIT.foreground, mirrorX: false },
        { key: 'island-12', corner: 'bottom', island: '12', focus: '121323', focusColor: UDIT.accent, box: { x: 900, y: 80, width: 640, height: 740 } },
        { key: 'island-31', corner: 'top', island: '31', focus: '313212', focusColor: UDIT.tertiary, glowB: UDIT.border },
        { key: 'island-21', corner: 'bottom', island: '21', focus: '212313', focusColor: UDIT.foreground, pitch: 16 },
        { key: 'island-13', corner: 'top', island: '13', focus: '131232', focusColor: UDIT.accent, mirrorX: false, glowB: UDIT.muted },
      ],
      render: renderIfsTree,
      figure: (v, k, total = 8) => ({
        title: `IFS component tree ${k + 1} of ${total}`,
        description: `The Sierpinski IFS address tree to depth ${IFS_DEPTH} (1,093 nodes): each child is one of three contraction maps applied to its parent; subtree w${v.island.split('').join('∘w')} and one root-to-leaf path are highlighted.`,
      }),
      params: (v) => ({ corner: v.corner, island: v.island, focus: v.focus, depth: IFS_DEPTH, mirrorX: v.mirrorX !== false }),
    },
    {
      key: 'lsystem-routes',
      stack: [SKILL.fractalArchitect, SKILL.canvas25d],
      latex: lsystem.record.latex,
      fidelity_status: 'EXACT',
      caption_rev: 2,
      formula: formulaFrom(lsystem),
      evidence: { reused_from_release: lsystem.source_release, citation_contract: lsystem.contract },
      variants: [
        { key: 'up-a', growth: 'up', route: 'CLCRCLC', nodeColor: UDIT.tertiary },
        { key: 'down-a', growth: 'down', route: 'RCLCRCL', nodeColor: UDIT.muted, glowB: UDIT.accent },
        { key: 'up-b', growth: 'up', route: 'LCRCLCR', branchColor: UDIT.tertiary, routeColor: UDIT.accent },
        { key: 'down-b', growth: 'down', route: 'CCLRCLC', mirrorX: true, nodeColor: UDIT.border },
        { key: 'up-c', growth: 'up', route: 'RLCRLCR', pitch: 24, glowB: UDIT.border },
        { key: 'down-c', growth: 'down', route: 'LRLCRCL', mirrorX: true, routeColor: UDIT.foreground, nodeColor: UDIT.accent },
        { key: 'up-d', growth: 'up', route: 'CLRCLRC', box: { x: 900, y: 60, width: 640, height: 780 }, branchColor: UDIT.primary },
        { key: 'down-d', growth: 'down', route: 'CRCLCRL', mirrorX: true, pitch: 16, nodeColor: UDIT.tertiary, glowB: UDIT.muted },
      ],
      render: renderLsystemRoutes,
      figure: (v, k, total = 8) => ({
        title: `L-system route map ${k + 1} of ${total}`,
        description: `The verified tree rule (R = ${LSYSTEM.R}, ${LSYSTEM.angleDeg}°, ${LSYSTEM.iterations} iterations) drawn ${v.growth === 'up' ? 'growing up' : 'hanging down, like a sitemap'}${v.mirrorX ? ', mirrored' : ''}, with one root-to-tip route highlighted.`,
      }),
      params: (v) => ({ ...LSYSTEM, growth: v.growth, route: v.route, mirrorX: !!v.mirrorX }),
    },
    {
      key: 'henon-dot-matrix',
      stack: [SKILL.fractalArchitect, SKILL.hexColor],
      latex: henon.record.latex,
      fidelity_status: 'EXACT',
      caption_rev: 2,
      formula: formulaFrom(henon),
      evidence: { reused_from_release: henon.source_release, citation_contract: henon.contract },
      variants: [
        { key: 'wide-8', turn: 0, pitch: 8, box: { x: 880, y: 300, width: 680, height: 300 }, bands: [UDIT.primary, UDIT.accent, UDIT.foreground] },
        { key: 'tall-9', turn: 90, pitch: 9, box: { x: 1120, y: 95, width: 400, height: 710 }, bands: [UDIT.muted, UDIT.primary, UDIT.accent] },
        { key: 'wide-10', turn: 180, pitch: 10, box: { x: 880, y: 300, width: 680, height: 300 }, bands: [UDIT.primary, UDIT.tertiary, UDIT.foreground], glowB: UDIT.muted },
        { key: 'tall-7', turn: -90, pitch: 7, box: { x: 1120, y: 95, width: 400, height: 710 }, bands: [UDIT.border, UDIT.accent, UDIT.foreground] },
        { key: 'square-8', turn: 0, pitch: 8, box: { x: 920, y: 140, width: 560, height: 620 }, bands: [UDIT.primary, UDIT.accent, UDIT.tertiary] },
        { key: 'wide-6', turn: 90, pitch: 6, box: { x: 860, y: 280, width: 700, height: 340 }, bands: [UDIT.tertiary, UDIT.primary, UDIT.accent], glowB: UDIT.accent },
        { key: 'tall-11', turn: 180, pitch: 11, box: { x: 1080, y: 80, width: 460, height: 740 }, bands: [UDIT.muted, UDIT.accent, UDIT.foreground] },
        { key: 'square-9', turn: -90, pitch: 9, box: { x: 940, y: 120, width: 540, height: 660 }, bands: [UDIT.primary, UDIT.border, UDIT.accent], glowB: UDIT.border },
      ],
      render: renderHenonMatrix,
      figure: (v, k, total = 8) => ({
        title: `Hénon dot matrix ${k + 1} of ${total}`,
        description: `${(HENON.iterations - HENON.warmup).toLocaleString('en-US')} Hénon iterates binned onto a ${v.pitch}-pixel dot matrix; dot size follows visit density.`,
      }),
      params: (v) => ({ ...HENON, turn: v.turn, pitch: v.pitch, box: v.box, bands: v.bands }),
    },
  ];
}

/* ------------------------------------------------------------------------------------------------
 * Release writer (shared)
 * ---------------------------------------------------------------------------------------------- */

function stackReceipt(kind, name, version, path) {
  const absolutePath = resolve(path);
  if (!existsSync(absolutePath)) throw new Error(`Version receipt source unavailable: ${absolutePath}`);
  const git = spawnSync('git', ['-C', dirname(absolutePath), 'rev-parse', 'HEAD'], { encoding: 'utf8' });
  return {
    kind,
    name,
    version,
    path: absolutePath,
    sha256: sha256(readFileSync(absolutePath)),
    git_commit: git.status === 0 ? git.stdout.trim() : null,
  };
}

const config = DECKS[deck];
const families = deck === 'fei' ? neoplasticFamilies() : fractalFamilies();

// Design iteration renders to a scratch dir and stops: drafts never enter the append-only archive.
if (process.env.PREVIEW_DIR) {
  mkdirSync(process.env.PREVIEW_DIR, { recursive: true });
  for (const family of families) {
    for (const [k, variant] of family.variants.entries()) {
      const stem = join(process.env.PREVIEW_DIR, `${family.key}-${k + 1}`);
      writeFileSync(`${stem}.svg`, family.render(variant, k));
      spawnSync('rsvg-convert', ['-w', String(W), '-h', String(H), '-o', `${stem}.png`, `${stem}.svg`]);
    }
  }
  console.log(`Preview only: ${process.env.PREVIEW_DIR}`);
  process.exit(0);
}

const captionDir = join(config.delivery, 'caption-manifests');
const indexPath = join(config.delivery, 'index.json');
mkdirSync(captionDir, { recursive: true });
mkdirSync(GROUNDING, { recursive: true });

const priorIndex = existsSync(indexPath) ? JSON.parse(readFileSync(indexPath, 'utf8')) : { schema_version: 1, releases: [] };
const releases = Array.isArray(priorIndex.releases) ? priorIndex.releases : [];
const runStart = Date.now();
const touched = [];

for (const [familyIndex, family] of families.entries()) {
  const familyStack = family.stack || config.stack;
  const publicStack = [...familyStack.map(({ kind, name, version }) => ({ kind, name, version })), { kind: 'renderer', name: RENDERER, version: GENERATOR_VERSION }];
  const credit = `Image by @ruvebal with ${publicStack.slice(0, -1).map((item) => `${item.name} ${item.version}`).join(', ')}, and ${RENDERER} ${GENERATOR_VERSION}.`;
  const outputs = family.variants.map((variant, k) => {
    const svg = family.render(variant, k);
    const svgSha256 = sha256(svg);
    const stem = `${BRAND}-cr-${family.key}-${String(k + 1).padStart(2, '0')}-${variant.key}-${svgSha256.slice(0, 12)}`;
    return { svg, file: `${stem}.svg`, png: `${stem}.png`, sha256: svgSha256, family: family.key, variant, k };
  });
  const releaseId = sha256(JSON.stringify({
    brand: BRAND,
    formula: family.latex,
    outputs: outputs.map((item) => item.sha256),
    stack: publicStack,
    ...(family.caption_rev ? { caption_rev: family.caption_rev } : {}),
  })).slice(0, 16);
  const captionPath = join(captionDir, `${releaseId}.json`);
  // Existing releases keep their date; new families get ordered timestamps so the deck order is stable.
  const createdAt = existsSync(captionPath)
    ? JSON.parse(readFileSync(captionPath, 'utf8')).created_at
    : new Date(runStart + familyIndex * 1000).toISOString();
  const originalDir = join(config.originals, `release-${releaseId}`);
  mkdirSync(originalDir, { recursive: true });

  for (const output of outputs) {
    const originalSvg = join(originalDir, output.file);
    const originalPng = join(originalDir, output.png);
    writeImmutable(originalSvg, output.svg);
    if (!existsSync(originalPng)) {
      const raster = spawnSync('rsvg-convert', ['-w', String(W), '-h', String(H), '-o', originalPng, originalSvg], { encoding: 'utf8' });
      if (raster.status !== 0) throw new Error(`PNG export failed for ${output.file}: ${raster.stderr || raster.stdout}`);
    }
    copyImmutable(originalSvg, join(config.delivery, output.file));
    copyImmutable(originalPng, join(config.delivery, output.png));
    output.png_sha256 = sha256(readFileSync(originalPng));
    output.uuid = uuidFromHash(`concepts-review-asset:${output.sha256}`);
    output.original_paths = { svg: originalSvg, png: originalPng };
  }

  const { mathml, uuid, ...formulaText } = family.formula;
  const formulaRecord = {
    uuid: uuid || uuidFromHash(`formula:${family.latex}`),
    fractal_hash256: sha256(family.latex),
    ...formulaText,
    latex: family.latex,
    ...(mathml ? { mathml } : {}),
  };
  const manifest = {
    schema_version: '1.0.0',
    kind: 'fractal-architect.figcaption-data',
    release_id: releaseId,
    created_at: createdAt,
    authorship: AUTHORSHIP,
    formulae: [formulaRecord],
    figures: outputs.map((output) => {
      const figure = family.figure(output.variant, output.k);
      return {
        uuid: output.uuid,
        title: figure.title,
        description: figure.description,
        figcaption: `${figure.title}. ${formulaRecord.display}. ${formulaRecord.basic_explanation} ${formulaRecord.citation.inline}.`,
        fractal_hash256: output.sha256,
        created_at: createdAt,
        authorship: AUTHORSHIP,
        formulae: [formulaRecord],
        delivery: { svg: output.file, png: output.png, svg_sha256: output.sha256, png_sha256: output.png_sha256 },
      };
    }),
  };
  writeImmutable(captionPath, `${JSON.stringify(manifest, null, 2)}\n`);

  if (!releases.some((item) => item.release_id === releaseId)) {
    releases.push({
      release_id: releaseId,
      created_at: createdAt,
      brand: BRAND,
      formula: { text: formulaRecord.display, latex: family.latex, fidelity_status: family.fidelity_status },
      caption: { source: formulaRecord.citation.chicago, source_evaluator_safe: true, credit },
      figcaption_manifest: `caption-manifests/${releaseId}.json`,
      studio_stack: publicStack,
      assets: outputs.map(({ file, png, sha256: svgSha, png_sha256, family: key, uuid: assetUuid }) => ({ family: key, uuid: assetUuid, svg: file, png, sha256: svgSha, png_sha256 })),
    });
  }

  // First receipt wins: the private provenance of a release is never rewritten.
  const receiptPath = join(GROUNDING, `concepts-review-${releaseId}.private.json`);
  if (!existsSync(receiptPath)) {
    const receipt = {
      status: 'CONCEPTS_REVIEW_ART_RELEASED',
      deck,
      family: family.key,
      release_id: releaseId,
      created_at: createdAt,
      formula_contract: { latex: family.latex, fidelity_status: family.fidelity_status, formula_uuid: formulaRecord.uuid, evidence: family.evidence },
      studio_stack: [
        ...familyStack.map((item) => stackReceipt(item.kind, item.name, item.version, join(SKILLS, item.path))),
        stackReceipt('renderer', RENDERER, GENERATOR_VERSION, SCRIPT),
      ],
      palette: deck === 'fei'
        ? { source: 'neoplasticizer §5 Web Atelier (dark)', roles: WA_DARK }
        : { source: 'concepts-review-deck.css :root tokens (no invented hues)', roles: UDIT },
      original_release_dir: originalDir,
      delivery_dir: config.delivery,
      public_caption_manifest: `caption-manifests/${releaseId}.json`,
      semantic_index: { provider: 'ollama', status: 'skipped', reason: 'optional retrieval metadata; never validates a formula or caption' },
      public_asset_policy: 'No corpus or local-architecture metadata is embedded in SVG/PNG outputs or public manifests.',
      outputs: outputs.map(({ file, png, sha256: svgSha, png_sha256, uuid: assetUuid, original_paths, variant }) => ({
        file,
        png,
        sha256: svgSha,
        png_sha256,
        uuid: assetUuid,
        original_paths,
        params: family.params(variant),
      })),
    };
    writeFileSync(receiptPath, `${JSON.stringify(receipt, null, 2)}\n`);
  }
  touched.push({ releaseId, family: family.key, assets: outputs.length, manifest });
}

// The deck's first family owns the pointer (as generate-pass-track-backgrounds.mjs does for its own family).
writeFileSync(indexPath, `${JSON.stringify({ schema_version: 1, current_release: touched[0].releaseId, releases }, null, 2)}\n`);

// Current pointer: every figure of the releases this run (re)confirmed, in index order.
const pointer = {
  schema_version: '1.0.0',
  kind: 'fractal-architect.figcaption-data',
  release_ids: touched.map((item) => item.releaseId),
  updated_at: touched.map((item) => item.manifest.created_at).sort().at(-1),
  authorship: AUTHORSHIP,
  formulae: touched.map((item) => item.manifest.formulae[0]),
  figures: touched.flatMap((item) => item.manifest.figures),
};
writeFileSync(join(config.delivery, 'figcaption-data.json'), `${JSON.stringify(pointer, null, 2)}\n`);

for (const item of touched) console.log(`release ${item.releaseId} · ${item.family} · ${item.assets} SVG+PNG`);
console.log(`Index: ${indexPath}`);
