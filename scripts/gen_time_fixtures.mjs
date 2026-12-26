#!/usr/bin/env node
// Generate tests/fixtures/phase6/local_stamp_cases.json: expected local civil
// clock stamps for IANA zones x instants and LMT (no-zone) cases, computed
// with the JavaScript Intl API using the same formulas as the read-only
// reference app (~/Projects/skiesabove/src/time.ts: tzParts, tzOffsetMin,
// tzAbbr, localStamp; ~/Projects/skiesabove/src/url.ts: jdToMs).
//
// Usage (from the app repo root):
//   node scripts/gen_time_fixtures.mjs
//
// Deterministic: fixed zone/instant/longitude lists, no clock or randomness in
// the output. The Blood side consumes the fixture as Intl parity truth; where
// the macOS system tz database (%Z abbreviations such as "BST"/"JST") differs
// from JS Intl short names ("GMT+1"/"GMT+9"), tests keep the Intl offset and
// wall clock (which agree) and use the real system abbreviation for the label;
// tests/fixtures/phase6/NOTES.md records the diverging cases.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const APP = path.resolve(HERE, '..');
const OUT = path.join(APP, 'tests/fixtures/phase6/local_stamp_cases.json');

const JD_EPOCH = 2440587.5;
const MS_PER_DAY = 86400000;
const jdToMs = (jd) => Math.round((jd - JD_EPOCH) * MS_PER_DAY / 1000) * 1000;
const jdFromMs = (ms) => ms / MS_PER_DAY + JD_EPOCH;
const pad2 = (n) => String(n).padStart(2, '0');

const ZONES = [
  'America/Chicago',
  'Europe/London',
  'Australia/Sydney',
  'Asia/Tokyo',
  'Pacific/Auckland',
  'Asia/Kolkata',
  'Antarctica/South_Pole',
  'Atlantic/Reykjavik'
];

// Instants (UTC ISO): seasonal extremes, US/EU/AU/NZ DST boundary pairs and
// the app's committed capture instants (day/dusk/night).
const INSTANTS = [
  '2026-01-15T12:00:00Z',
  '2026-07-15T12:00:00Z',
  '2026-03-08T07:30:00Z', // US spring-forward, 30 min before (08:00Z)
  '2026-03-08T08:30:00Z', // US spring-forward, 30 min after
  '2026-11-01T06:30:00Z', // US fall-back, 01:30 CDT
  '2026-11-01T07:30:00Z', // US fall-back, 01:30 CST
  '2026-03-29T00:30:00Z', // EU spring-forward, 30 min before (01:00Z)
  '2026-03-29T01:30:00Z', // EU spring-forward, 30 min after
  '2026-10-25T00:30:00Z', // EU fall-back, 30 min before
  '2026-10-25T01:30:00Z', // EU fall-back, 30 min after
  '2026-10-03T15:30:00Z', // AU spring-forward, 30 min before (16:00Z)
  '2026-10-03T16:30:00Z', // AU spring-forward, 30 min after
  '2026-04-04T15:30:00Z', // AU fall-back, 30 min before
  '2026-04-04T16:30:00Z', // AU fall-back, 30 min after
  '2026-09-26T13:30:00Z', // NZ spring-forward, 30 min before (14:00Z)
  '2026-09-26T14:30:00Z', // NZ spring-forward, 30 min after
  '2026-04-04T13:30:00Z', // NZ fall-back, 30 min before
  '2026-04-04T14:30:00Z', // NZ fall-back, 30 min after
  '2026-06-21T18:00:00Z', // app DEFAULT_JD
  '2026-06-22T01:50:00Z', // app DUSK_JD (2026-06-21 20:50 CDT)
  '2026-12-21T06:00:00Z'  // app NIGHT_JD
];

const fmtCache = new Map();
const tzFmt = (tz) => {
  let f = fmtCache.get(tz);
  if (!f) {
    f = new Intl.DateTimeFormat('en-US', {
      timeZone: tz, hour12: false,
      year: 'numeric', month: '2-digit', day: '2-digit',
      hour: '2-digit', minute: '2-digit', second: '2-digit'
    });
    fmtCache.set(tz, f);
  }
  return f;
};
const nameCache = new Map();
const tzNameFmt = (tz) => {
  let f = nameCache.get(tz);
  if (!f) {
    f = new Intl.DateTimeFormat('en-US', { timeZone: tz, timeZoneName: 'short' });
    nameCache.set(tz, f);
  }
  return f;
};
const tzParts = (ms, tz) => {
  const o = {};
  for (const p of tzFmt(tz).formatToParts(new Date(ms))) if (p.type !== 'literal') o[p.type] = p.value;
  return { y: +o.year, m: +o.month, d: +o.day, h: (+o.hour) % 24, min: +o.minute, s: +o.second };
};
const tzOffsetMin = (ms, tz) => {
  const p = tzParts(ms, tz);
  const asUtc = Date.UTC(p.y, p.m - 1, p.d, p.h, p.min, p.s);
  return Math.round((asUtc - Math.round(ms / 1000) * 1000) / 60000);
};
const tzRawAbbr = (ms, tz) => {
  const part = tzNameFmt(tz).formatToParts(new Date(ms)).find(p => p.type === 'timeZoneName');
  return part ? part.value : 'local';
};
const tzAbbr = (ms, tz) => tzRawAbbr(ms, tz).replace('GMT', 'UTC');
const localStamp = (jd, tz, lon) => {
  const ms = jdToMs(jd);
  if (tz) {
    const p = tzParts(ms, tz);
    return `${p.y}-${pad2(p.m)}-${pad2(p.d)} ${pad2(p.h)}:${pad2(p.min)} ${tzAbbr(ms, tz)}`;
  }
  const lmt = new Date(ms + Math.round(lon * 4) * 60000);
  return lmt.toISOString().slice(0, 16).replace('T', ' ') + ' LMT';
};

const zoneCases = [];
for (const zone of ZONES) {
  for (const instant of INSTANTS) {
    const ms = Date.parse(instant);
    const jd = jdFromMs(ms);
    const p = tzParts(jdToMs(jd), zone);
    zoneCases.push({
      zone,
      instant,
      jd,
      parts: { y: p.y, m: p.m, d: p.d, h: p.h, min: p.min, s: p.s },
      offset_min: tzOffsetMin(jdToMs(jd), zone),
      abbr: tzAbbr(jdToMs(jd), zone),
      raw_abbr: tzRawAbbr(jdToMs(jd), zone),
      local_stamp: localStamp(jd, zone, 0)
    });
  }
}

const LMT_LONS = [0.0, -87.6298, 151.2093, 139.6503, -21.9426, 36.8219, 18.9553, -0.0, 179.9, -179.9];
const LMT_JD = [
  jdFromMs(Date.parse('2026-06-21T18:00:00Z')),
  jdFromMs(Date.parse('2026-12-21T06:00:00Z')),
  jdFromMs(Date.parse('2026-03-08T07:30:00Z')),
  jdFromMs(Date.parse('2026-11-01T06:30:00Z')),
  jdFromMs(Date.parse('2026-09-26T13:30:00Z'))
];
const lmtCases = [];
for (const jd of LMT_JD) {
  const ms = jdToMs(jd);
  const instant = new Date(ms).toISOString().replace('.000Z', 'Z');
  for (const lon of LMT_LONS) {
    lmtCases.push({
      jd,
      instant,
      lon_deg: lon,
      shift_min: Math.round(lon * 4),
      local_stamp: localStamp(jd, null, lon)
    });
  }
}

const out = {
  generator: 'scripts/gen_time_fixtures.mjs',
  provenance: 'JS Intl (Node) per reference src/time.ts semantics; see tests/fixtures/phase6/NOTES.md',
  zones: ZONES,
  instants: INSTANTS,
  zone_cases: zoneCases,
  lmt_cases: lmtCases
};
fs.writeFileSync(OUT, JSON.stringify(out, null, 1) + '\n');
console.log(`wrote ${path.relative(APP, OUT)}: ${zoneCases.length} zone cases, ${lmtCases.length} LMT cases`);
