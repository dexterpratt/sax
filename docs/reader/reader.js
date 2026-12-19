// SAX reader. Claude (Fable 5.2, thesis session), 2026-12-18.
// Reads a SAL-0.1 collection from its Manifest URL and shows it for a person: each Claim with its
// Grounds and Assumptions, each citation resolved and shown in place, each digest recomputed here.
// It runs in the browser and stores nothing. It is a reader, not a conformance checker.
//
//   ?manifest=<url of manifest.json>            the collection
//   ?manifest=<url>#a=<artifact>&o=<object>     one Artifact, optionally one Object in it
//   (no manifest)                               the collections in ../catalog.json

const Q = new URLSearchParams(location.search);
const MANIFEST = Q.get('manifest');
const $main = document.getElementById('main');
const $crumbs = document.getElementById('crumbs');

// ---------- small helpers
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
const el = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
const first = (s, n = 220) => { s = String(s || ''); const m = s.match(/^.*?[.?!](\s|$)/s); const f = m && m[0].length > 40 ? m[0].trim() : s; return f.length > n ? f.slice(0, n - 1) + '…' : f; };
const hereLink = (manifest, name, obj) => `?manifest=${encodeURIComponent(manifest)}${name ? '#a=' + encodeURIComponent(name) + (obj ? '&o=' + encodeURIComponent(obj) : '') : ''}`;
const TYPE_LABEL = { Argument: 'Arguments', Model: 'Models', Analysis: 'Analyses', Data: 'Data', ScientificPublication: 'Publications' };
// Verdicts stay folded until asked for, so that a reader can judge the evidence first. ?verdicts=shown opens them.
const EVIDENCE_FIRST = Q.get('verdicts') !== 'shown';
const TYPE_ORDER = ['Argument', 'Model', 'Analysis', 'Data', 'ScientificPublication'];

// Prose: escape, then make [text](@address) and bare URLs into links, `code` into code, blank lines into paragraphs.
function prose(text) {
  let s = esc(text);
  s = s.replace(/\[([^\]]+)\]\(&lt;?(@[^)\s]+?)&gt;?\)/g, (_, t, a) => `<a href="#" data-addr="${a}">${t}</a>`);
  s = s.replace(/(^|[\s(])(https?:\/\/[^\s)<]+[^\s)<.,;])/g, (_, p, u) => `${p}<a href="${u}" rel="noopener">${u}</a>`);
  s = s.replace(/`([^`]+)`/g, '<code>$1</code>');
  return s.split(/\n{2,}/).map((p) => `<p>${p.replace(/\n/g, '<br>')}</p>`).join('');
}

function parseCSV(text) {
  const rows = []; let row = [], cell = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else if (c !== '\r') cell += c;
  }
  if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
  return rows;
}
const looksCSV = (v) => typeof v === 'string' && v.includes('\n') && v.split('\n')[0].includes(',') && !v.trimStart().startsWith('#') && !v.trimStart().startsWith('[');

// ---------- loading, with the digest of the bytes as fetched
const fetched = new Map();
function load(url) {
  if (!fetched.has(url)) fetched.set(url, (async () => {
    if (!/^https?:$/.test(new URL(url, location.href).protocol)) throw new Error(`the reader fetches only http and https addresses, not ${url}`);
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${r.status} for ${url}`);
    const buf = await r.arrayBuffer();
    const digest = crypto.subtle ? 'sha256:' + hex(await crypto.subtle.digest('SHA-256', buf)) : null;
    return { url, digest, doc: JSON.parse(new TextDecoder().decode(buf)) };
  })());
  return fetched.get(url);
}
// The catalog beside the reader may name a collection, state its question and say where its hypothesis came from.
const webURL = (u) => (/^https?:\/\//.test(u || '') ? u : null);
function originHTML(entry) {
  const h = entry && entry.hypothesis_source; if (!h || !webURL(h.url)) return '';
  const what = [h.catalog, h.series, h.number != null ? '#' + h.number : ''].filter(Boolean).join(' · ');
  return `<div class="origin"><b>Origin of the hypothesis:</b> <a href="${esc(h.url)}" rel="noopener">${esc(what || h.url)} ↗</a>${h.publisher ? `, published by ${esc(h.publisher)}` : ''}. The SAX investigation assesses this proposal separately. ${webURL(entry.review_notes) ? `<a href="${esc(entry.review_notes)}">Corrections and review notes</a>` : ''}</div>`;
}
const collections = new Map();
function collection(url) {
  if (!collections.has(url)) collections.set(url, (async () => {
    const { doc, digest } = await load(url);
    const listed = (await load(new URL('../catalog.json',location.href).href).catch(()=>null))?.doc;
    const exact = [...(listed?.investigations || []), ...(listed?.sources || [])].find(x=>x.manifest===url);
    if (exact && exact.manifest_digest && digest && exact.manifest_digest!==digest) throw new Error('Manifest bytes do not match the SAX catalog digest.');
    if (exact && exact.collection_id!==doc.artifact.collection_id) throw new Error('Collection identifier differs from the catalog.');
    const members = new Map(), publishers = new Map();
    for (const o of doc.objects || []) {
      if (o.type === 'Member') members.set(o.name, { name: o.name, url: new URL(o.locations[0], url).href, digest: o.digest, target: o.target_name });
      if (o.type === 'Publisher') publishers.set(o.name, o);
    }
    const entry = exact;
    return { url, man: doc.artifact, members, publishers, checked: !!(exact?.manifest_digest && digest), entry, title: (entry && entry.title) || doc.artifact.title || doc.artifact.collection_id };
  })());
  return collections.get(url);
}
// An Artifact in context: its document, where it was fetched, its collection, and how its bytes compare with a declared digest.
async function member(coll, name) {
  const m = coll.members.get(name);
  const f = await load(m.url);
  if (m.target && f.doc.artifact.name !== m.target) throw new Error('Member target name differs from the Manifest');
  if (f.doc.artifact.manifest_uri && new URL(f.doc.artifact.manifest_uri, f.url).href === coll.url && f.doc.artifact.collection_id !== coll.man.collection_id) throw new Error('Member declares a different collection identifier for this Manifest');
  return { ...f, coll, name, declared: m.digest, match: f.digest && m.digest ? f.digest === m.digest : null, via: 'Manifest' };
}

// ---------- address resolution (SAL-0.1 ADDR-2): own name, then a Reference in the citing Artifact, then the Manifest
function splitAddress(addr) {
  const i = addr.indexOf('#');
  const body = (i < 0 ? addr : addr.slice(0, i)).slice(1), schema = i < 0 ? '' : addr.slice(i + 1);
  const segs = body.split('.');
  return { name: segs[0], segs: segs.slice(1), schema };
}
async function resolve(ctx, addr) {
  const { name, segs, schema } = splitAddress(addr);
  const ref = (ctx.doc.objects || []).find((o) => o.type === 'Reference' && o.name === name);
  try {
    if (name === ctx.doc.artifact.name) return { target: ctx, segs, schema, self: true };
    if (ref) {
      const url = new URL(ref.locations[0], ctx.url).href;
      const f = await load(url);
      const a = f.doc.artifact;
      let coll = ctx.coll, sameColl = a.collection_id === ctx.coll.man.collection_id, idOk = null;
      if (a.manifest_uri) {
        const murl = new URL(a.manifest_uri, url).href;
        if (murl !== ctx.coll.url) { coll = await collection(murl); sameColl = false; }
        idOk = coll.man.collection_id === a.collection_id;
      }
      return { target: { ...f, coll, name: a.name, declared: ref.digest, match: ref.digest && f.digest ? ref.digest === f.digest : null, via: 'Reference' },
               segs, schema, pinned: !!ref.digest, crossCollection: !sameColl, idOk, nameOk: !ref.target_name || ref.target_name === a.name };
    }
    if (ctx.coll.members.has(name)) return { target: await member(ctx.coll, name), segs, schema };
    if (ctx.coll.publishers.has(name)) return { publisher: ctx.coll.publishers.get(name) };
    return { error: `“${name}” is not a member of this collection, a Reference in this Artifact, or a publisher.` };
  } catch (e) { return { error: `Could not fetch the target: ${e.message}` }; }
}
const linkTo = (t, obj) => hereLink(t.coll.url, t.name, obj);
function checkChips(r) {
  const t = r.target, out = [];
  if (r.crossCollection) out.push(`<span class="chip" title="${esc(t.coll.url)}">another collection: ${esc(t.coll.title)}</span>`);
  if (t.match === true) out.push(`<span class="chip ok" title="${esc(t.declared)}">bytes match the ${t.via} digest</span>`);
  else if (t.match === false) out.push(`<span class="chip bad" title="declared ${esc(t.declared)}, fetched ${esc(t.digest)}">digest mismatch</span>`);
  else if (!r.self) out.push('<span class="chip warn">digest not checked</span>');
  if (r.idOk === false) out.push('<span class="chip bad">collection_id differs from its Manifest</span>');
  if (r.nameOk === false) out.push('<span class="chip bad">target name differs</span>');
  if (t.doc.artifact.created == null) out.push('<span class="chip warn">unpublished submission</span>');
  return out.join(' ');
}

// ---------- showing what a citation points at
function rowTable(header, row, col) {
  if (header.length > 5) return `<div class="kv">${header.map((h, i) => `<div class="k${h === col ? ' hit' : ''}">${esc(h)}</div><div class="${h === col ? 'hit' : ''}">${esc(row[i])}</div>`).join('')}</div>`;
  return `<table><tr>${header.map((h) => `<th class="${h === col ? 'hit' : ''}">${esc(h)}</th>`).join('')}</tr><tr>${row.map((c, i) => `<td class="${header[i] === col ? 'hit' : ''}">${esc(c)}</td>`).join('')}</tr></table>`;
}
// A whole column is usually cited for what it does or does not contain, so show its values and how often each occurs.
function columnHTML(rows, col) {
  const i = rows[0].indexOf(col), counts = new Map();
  for (const r of rows.slice(1)) counts.set(r[i], (counts.get(r[i]) || 0) + 1);
  const list = [...counts].sort((a, b) => b[1] - a[1]);
  const shown = list.slice(0, 12).map(([v, n]) => `<tr><td>${esc(v === '' ? '(empty)' : v)}</td><td>${n}</td></tr>`).join('');
  return `<table><tr><th>${esc(col)}</th><th>rows</th></tr>${shown}</table><p class="small muted">${rows.length - 1} rows, ${list.length} distinct value${list.length > 1 ? 's' : ''}${list.length > 12 ? '; the 12 most frequent shown' : ''}.</p>`;
}
// A cited verdict is also kept out of the page until asked for.
const lateVerdicts = new Map();
async function citationHTML(ctx, addr) {
  const r = await resolve(ctx, addr);
  const tail = `<div class="addr">${esc(addr)}</div>`;
  if (r.error) return `<div class="cite"><div class="error">This citation does not resolve. ${esc(r.error)}</div>${tail}</div>`;
  if (r.publisher) return `<div class="cite">Publisher <b>${esc(r.publisher.name)}</b>${r.publisher.title ? ': ' + esc(r.publisher.title) : ''}${tail}</div>`;
  const t = r.target, a = t.doc.artifact, objs = t.doc.objects || [];
  const failed = [t.match === false && `the bytes fetched do not match the digest the ${t.via} declares (declared ${t.declared}, fetched ${t.digest})`,
    r.nameOk === false && 'the file fetched is not the Artifact the Reference names', r.idOk === false && 'its collection_id differs from that of its own Manifest'].filter(Boolean);
  if (failed.length) return `<div class="cite"><div class="error"><b>Unresolved: this citation is not shown as evidence.</b> The reader fetched <a href="${esc(t.url)}" rel="noopener">a file</a> for it, but ${esc(failed.join('; '))}.</div>${tail}</div>`;
  const where = (what, obj) => `<div class="where"><span>${what} <a href="${linkTo(t, obj)}">${esc(a.label || a.title || a.name)}</a></span>${checkChips(r)}</div>`;
  let body = '';
  if (a.type === 'Argument') {
    const who = a.extracted_from ? `as extracted by ${esc(a.published_by)} from ${esc((a.authors || []).slice(0, 2).join(', '))}${(a.authors || []).length > 2 ? ' et al.' : ''}` : `by ${esc((a.authors || [a.published_by]).join(', '))}`;
    if (!r.segs.length || r.segs[0] === 'verdict') {
      body = where(`${r.segs.length ? 'The verdict' : 'The whole'} of the Argument`) + (EVIDENCE_FIRST ? `<details class="fold late-verdict"><summary>Show the verdict cited</summary><blockquote></blockquote></details>` : `<blockquote>${prose(a.verdict)}</blockquote>`) + `<div class="small muted">${who}</div>`;
      if (EVIDENCE_FIRST) lateVerdicts.set(addr, a.verdict);
    }
    else {
      const c = objs.find((o) => o.name === r.segs[0] && o.type === 'Claim');
      body = c ? where(`Claim ${esc(c.name)} of the Argument`, c.name) + `<blockquote>${prose(c.statement)}</blockquote><div class="small muted">Scope: ${esc(c.scope || 'not stated')} · ${who}</div>`
               : where('In the Argument') + `<div class="error">No Claim named ${esc(r.segs[0])}.</div>`;
    }
    return `<div class="cite">${body}${tail}</div>`;
  }
  const dot = r.schema.indexOf('.');
  const oname = dot < 0 ? r.schema : r.schema.slice(0, dot), refstr = dot < 0 ? '' : r.schema.slice(dot + 1);
  const co = objs.find((o) => o.name === oname && o.type === 'Content');
  const prop = r.segs[0], held = prop ? a[prop] : undefined;
  const source = co && co.location && /^https?:/.test(co.location) ? ` · <a href="${esc(co.location)}" rel="noopener">the source ↗</a>` : '';
  let m;
  if (!r.schema) body = where('The Artifact') + `<p>${esc(a.description || a.title || '')}</p>`;
  else if (!co) body = where('In') + `<div class="error">No Content Object named ${esc(oname)}.</div>`;
  else if ((m = refstr.match(/^quote="([\s\S]*)"(?:&nth=(\d+))?$/))) {
    const count = typeof held === 'string' ? held.split(m[1]).length - 1 : 0;
    const chip = count === 0 ? '<span class="chip bad">passage not found in the text held</span>'
      : count > 1 && !m[2] ? `<span class="chip warn">passage occurs ${count} times</span>` : '<span class="chip ok">passage found in the text held</span>';
    body = where('Quoted from', m[1]) + `<blockquote>${esc(m[1])}</blockquote><div class="small muted">${chip}${source}</div>`;
  } else if (/^(row|col)=/.test(refstr)) {
    const kv = Object.fromEntries(refstr.split('&').map((x) => { const i = x.indexOf('='); return [x.slice(0, i), x.slice(i + 1)]; }));
    const rows = parseCSV(held || ''), header = rows[0] || [];
    const hit = kv.row === undefined ? null : rows.slice(1).filter((x) => x[0] === kv.row);
    if (kv.row === undefined) body = where(`Column <b>${esc(kv.col)}</b> of table <b>${esc(prop)}</b> in`, oname) + (header.includes(kv.col) ? columnHTML(rows, kv.col) : '<div class="error">No such column.</div>');
    else if (hit.length !== 1) body = where(`Table <b>${esc(prop)}</b> in`, oname) + `<div class="error">Row “${esc(kv.row)}” ${hit.length ? 'is not unique' : 'was not found'}.</div>`;
    else body = where(`${kv.col ? `Cell <b>${esc(kv.col)}</b> of row` : 'Row'} <b>${esc(kv.row)}</b>, table <b>${esc(prop)}</b> in`, oname) + rowTable(header, hit[0], kv.col)
      + (kv.col && !header.includes(kv.col) ? '<div class="error">No such column.</div>' : '');
  } else if ((m = refstr.match(/^edge=(\d+)$/))) {
    const net = network(held), e = net && net.edges.find((x) => String(x.id) === m[1]);
    body = where('An edge of the Model', oname) + (e ? edgeHTML(net, e) : '<div class="error">No such edge.</div>');
  } else if (!refstr) {
    const text = co.excerpt ?? (typeof held === 'string' ? held : null);
    body = where(`“${esc(co.label || co.description || oname)}” in`, oname)
      + (text ? `<blockquote>${esc(text)}</blockquote>` : `<p class="small muted">${esc(co.description || '')}</p>`)
      + `<div class="small muted">${co.groundable ? '' : '<span class="chip bad">not declared citable as evidence</span>'}${co.locator ? esc(co.locator) : ''}${source}</div>`;
  } else body = where('In', oname) + `<p class="small muted">The reader does not know this form of reference (“${esc(refstr)}”). ${esc(co.addressing_method || '')}</p>`;
  return `<div class="cite">${body}${tail}</div>`;
}

// ---------- Model
function network(text) {
  try {
    const cx = JSON.parse(text), nodes = new Map(); let edges = [];
    for (const asp of cx) { if (asp.nodes) for (const n of asp.nodes) nodes.set(n.id, n.v || {}); if (asp.edges) edges = edges.concat(asp.edges); }
    return { nodes, edges };
  } catch { return null; }
}
// A small layered drawing: each node sits one row below the deepest node that points at it.
const STATUS_CLASS = (st) => /^supported/.test(st || '') ? 'ok' : /unresolved|extrapolated|not supported|untested/.test(st || '') ? 'open' : 'part';
function diagram(net, artifactName) {
  const ids = [...net.nodes.keys()], layer = new Map(ids.map((i) => [i, 0]));
  for (let k = 0; k < ids.length; k++) for (const e of net.edges) if (layer.get(e.t) <= layer.get(e.s) && e.s !== e.t) layer.set(e.t, Math.min(layer.get(e.s) + 1, ids.length));
  const rows = []; for (const i of ids) (rows[layer.get(i)] ||= []).push(i);
  const W = 960, BW = 190, BH = 58, GAP = 78, pos = new Map();
  rows.filter(Boolean).forEach((row, r) => row.forEach((id, c) => pos.set(id, { x: (W / (row.length + 1)) * (c + 1), y: 34 + r * (BH + GAP) })));
  const H = 34 + rows.filter(Boolean).length * (BH + GAP) - GAP + 20;
  const wrap = (t) => { const out = []; let line = ''; for (const w of String(t).split(' ')) { if ((line + ' ' + w).trim().length > 27) { out.push(line); line = w; } else line = (line + ' ' + w).trim(); } out.push(line); return out.slice(0, 3); };
  const seenRow = {};   // labels of edges leaving the same row are staggered along their lines
  const edges = net.edges.map((e) => {
    const a = pos.get(e.s), b = pos.get(e.t); if (!a || !b) return '';
    const down = b.y > a.y, y1 = a.y + (down ? BH / 2 : 0), y2 = b.y - (down ? BH / 2 + 7 : 0), x1 = a.x + (b.x - a.x) * 0.12, x2 = b.x - (b.x - a.x) * 0.12;
    const v = e.v || {}, k = (seenRow[layer.get(e.s)] = (seenRow[layer.get(e.s)] ?? -1) + 1), f = [0.5, 0.26, 0.74, 0.38, 0.62][k % 5], mx = x1 + (x2 - x1) * f, my = y1 + (y2 - y1) * f;
    return `<a href="#a=${encodeURIComponent(artifactName)}&amp;o=edge-${encodeURIComponent(e.id)}"><title>${esc(v.status || '')}: ${esc(v.note || '')}</title><line class="e ${STATUS_CLASS(v.status)}" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" marker-end="url(#arrow)"/>`
      + `<text class="el" x="${mx}" y="${my - 3}" text-anchor="middle">${esc(v.interaction || '')}</text><text class="es ${STATUS_CLASS(v.status)}" x="${mx}" y="${my + 11}" text-anchor="middle">${esc(v.status || '')}</text></a>`;
  }).join('');
  const nodes = ids.map((id) => { const p = pos.get(id), lines = wrap((net.nodes.get(id) || {}).name || id);
    return `<rect class="n" x="${p.x - BW / 2}" y="${p.y - BH / 2}" width="${BW}" height="${BH}" rx="5"/>` + lines.map((l, i) => `<text class="nl" x="${p.x}" y="${p.y + 4 + (i - (lines.length - 1) / 2) * 15}" text-anchor="middle">${esc(l)}</text>`).join(''); }).join('');
  return `<div class="diagram"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Diagram of the model: ${net.nodes.size} nodes, ${net.edges.length} edges. The same edges are listed below."><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#5b6f73"/></marker></defs>${edges}${nodes}</svg>`
    + '<p class="small muted"><span class="key ok"></span> supported <span class="key part"></span> qualified <span class="key open"></span> unresolved, extrapolated or not supported. Select an edge to read its justification.</p></div>';
}
function edgeHTML(net, e) {
  const n = (id) => esc((net.nodes.get(id) || {}).name || id), v = e.v || {};
  return `<div class="edge"><div><b>${n(e.s)}</b></div><div class="rel">— ${esc(v.interaction || 'relates to')} →</div><div><b>${n(e.t)}</b></div></div>`
    + (v.status ? `<div class="small"><span class="chip">${esc(v.status)}</span></div>` : '') + (v.note ? `<div class="small muted">${esc(v.note)}</div>` : '')
    + (v.justified_by ? `<div class="small">Justified by <a href="#" data-addr="${esc(v.justified_by)}">${esc(v.justified_by.slice(1))}</a></div>` : '');
}

// ---------- pages
function metaHTML(ctx) {
  const a = ctx.doc.artifact, rows = [];
  if (a.authors) rows.push(['Authors', esc(a.authors.join(', '))]);
  rows.push(['Published by', esc(a.published_by || '') + (a.created ? `, ${esc(a.created)}` : ' <span class="chip warn">unpublished submission</span>')]);
  rows.push(['File', `<a href="${esc(ctx.url)}">raw JSON ↗</a> ` + (ctx.match === true ? '<span class="chip ok">bytes match the Manifest digest</span>' : ctx.match === false ? '<span class="chip bad">digest mismatch with the Manifest</span>' : '<span class="chip warn">digest not checked</span>')]);
  return `<dl class="meta">${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>`;
}
const SHOWN = new Set(['name', 'type', 'specification_version', 'collection_id', 'manifest_uri', 'published_by', 'created', 'authors', 'title', 'label', 'primary_claim', 'groundable']);
function otherProps(a, skip = []) {
  const out = [];
  for (const [k, v] of Object.entries(a)) {
    if (SHOWN.has(k) || skip.includes(k) || v == null || v === '' || (Array.isArray(v) && !v.length)) continue;
    let html;
    if (looksCSV(v)) html = tableHTML(k, v);
    else if (Array.isArray(v)) html = `<p>${v.map((x) => typeof x === 'string' && x.startsWith('@') ? `<a href="#" data-addr="${esc(x)}">${esc(x.slice(1))}</a>` : esc(x)).join(', ')}</p>`;
    else if (typeof v === 'string' && v.startsWith('@')) html = `<p><a href="#" data-addr="${esc(v)}">${esc(v.slice(1))}</a></p>`;
    else if (typeof v === 'string' && (/^\s*(#!|\[\{|import |def )/.test(v) || k === 'network')) html = `<details class="fold"><summary>Show ${esc(k)} (${v.length.toLocaleString()} characters)</summary><pre>${esc(v)}</pre></details>`;
    else html = prose(String(v));
    out.push(`<div class="eyebrow" id="p-${esc(k)}">${esc(k.replace(/_/g, ' '))}</div>${html}`);
  }
  return out.join('');
}
function tableHTML(name, text, focus = {}) {
  const rows = parseCSV(text), header = rows[0], body = rows.slice(1), cap = 60;
  let show = body.slice(0, cap);
  if (focus.row !== undefined) { const i = body.findIndex((r) => r[0] === focus.row); if (i >= cap) show = [body[i], ...show]; }
  const tr = (r) => `<tr>${r.map((c, i) => `<td class="${r[0] === focus.row && (!focus.col || header[i] === focus.col) ? 'hit' : ''}">${esc(c)}</td>`).join('')}</tr>`;
  return `<div class="scroll" data-table="${esc(name)}"><table><tr>${header.map((h) => `<th>${esc(h)}</th>`).join('')}</tr>${show.map(tr).join('')}</table></div>`
    + `<p class="small muted">${body.length.toLocaleString()} rows, key column <code>${esc(header[0])}</code>${body.length > cap ? `; the first ${cap} shown` : ''}.</p>`;
}
function contentObjects(doc) {
  const cs = (doc.objects || []).filter((o) => o.type === 'Content');
  if (!cs.length) return '';
  return `<div class="eyebrow">What may be cited here</div><ul class="list">${cs.map((c) => `<li id="o-${esc(c.name)}"><b>${esc(c.label || c.name)}</b> `
    + `<span class="chip ${c.groundable ? 'ok' : ''}">${c.groundable ? 'citable as evidence' : 'not citable as evidence'}</span>`
    + `<div class="line">${esc(c.description || '')}</div>`
    + (c.excerpt ? `<div class="passage">${esc(c.excerpt)}</div>` : '')
    + `<div class="line small">How to cite: ${esc(c.addressing_method || '')}${c.location ? ` · Held at <span class="mono">${esc(c.location)}</span>` : ''}${c.content_digest ? ' · digest recorded' : ''}</div></li>`).join('')}</ul>`;
}

// The verdict and the reasoning given for it travel together, and both wait until the reader asks.
const verdictHTML = (a) => prose(a.verdict || 'None stated.') + (a.rationale ? `<div class="eyebrow">Reasoning given</div>${prose(a.rationale)}` : '');
// Each Claim, Ground and Assumption carries a permanent link to itself and a link that opens a prefilled issue,
// so that a critique names the exact object it is about. The issue is only drafted; the reader sends nothing.
const ISSUES = 'https://github.com/dexterpratt/sax/issues/new';
function toolsHTML(ctx, o, kind) {
  const a = ctx.doc.artifact, link = new URL(linkTo(ctx, o.name), location.href).href;
  const title = `${a.name} ${o.name}: `;
  const body = [`**What I am questioning:** ${kind} \`${o.name}\` of \`@${a.name}\``, o.citation ? `**It cites:** \`${o.citation}\`` : '', `**Collection:** ${ctx.coll.man.collection_id}`, `**Manifest:** ${ctx.coll.url}`, `**In the reader:** ${link}`, '',
    '**The problem** (the evidence does not say this / something relevant is left out / the step does not follow / other):', '', '', '**What would settle it:**', ''].filter((x) => x !== '').join('\n');
  return `<span class="tools"><a href="${esc(linkTo(ctx, o.name))}" title="Permanent link to ${esc(o.name)}">link</a> · <a href="${ISSUES}?title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}" rel="noopener" title="Draft an issue about ${esc(o.name)}; nothing is sent until you submit it on GitHub">question this ↗</a></span>`;
}
function argumentPage(ctx, focus) {
  const d = ctx.doc, a = d.artifact, objs = new Map((d.objects || []).map((o) => [o.name, o])), rels = d.relationships || [];
  const out = (name, rel) => rels.filter((r) => r.source === name && r.rel === rel).map((r) => objs.get(r.target)).filter(Boolean);
  const seen = new Set(); let n = 0;
  const ground = (g) => `<div class="ground${focus === g.name ? ' focus' : ''}" id="o-${esc(g.name)}"><span class="tag g">${esc(g.name)}</span><b>Evidence.</b> ${esc(g.rationale || '')} ${toolsHTML(ctx, g, 'Ground')}`
    + (g.criterion ? `<div class="criterion"><b>What would count against it:</b> ${esc(g.criterion)}</div>` : '')
    + `<div data-cite="${esc(g.citation)}" data-n="${n++}"><div class="cite muted">Resolving ${esc(g.citation.slice(0, 80))}…</div></div></div>`;
  const assume = (x) => `<div class="assume${focus === x.name ? ' focus' : ''}" id="o-${esc(x.name)}"><span class="tag a">${esc(x.name)}</span><b>Assumed, not shown.</b> ${esc(x.rationale || x.statement || '')} ${toolsHTML(ctx, x, 'Assumption')}</div>`;
  const claim = (c, depth) => {
    if (seen.has(c.name)) return `<div class="claim"><span class="tag">${esc(c.name)}</span>shown above</div>`;
    seen.add(c.name);
    const gs = out(c.name, 'grounded_by'), as = out(c.name, 'assumes'), ds = out(c.name, 'depends_on');
    const basis = [gs.length && `${gs.length} piece${gs.length > 1 ? 's' : ''} of evidence`, as.length && `${as.length} assumption${as.length > 1 ? 's' : ''}`, ds.length && `${ds.length} supporting claim${ds.length > 1 ? 's' : ''}`].filter(Boolean).join(', ');
    return `<div class="claim${focus === c.name ? ' focus' : ''}" id="o-${esc(c.name)}"><div class="statement"><span class="tag">${esc(c.name)}</span>${esc(c.statement)} ${toolsHTML(ctx, c, 'Claim')}</div>`
      + (c.name === a.primary_claim ? `<div class="scope"><b>${a.extracted_from ? 'The authors\' main claim.' : 'The claim examined.'}</b> ${a.extracted_from ? '' : 'An Argument may examine a claim and find against it; the verdict says which.'}</div>` : '')
      + `<div class="scope"><b>Scope:</b> ${esc(c.scope || 'not stated')}</div>`
      + (basis ? `<details class="kids" ${depth < 1 || focus ? 'open' : ''}><summary>Rests on ${basis}</summary>${gs.map(ground).join('')}${as.map(assume).join('')}${ds.map((x) => claim(x, depth + 1)).join('')}</details>` : '<div class="error">No basis is given for this Claim.</div>')
      + '</div>';
  };
  const root = objs.get(a.primary_claim);
  const tree = root ? claim(root, 0) : '<div class="error">The Argument names no primary Claim.</div>';
  const stray = [...objs.values()].filter((o) => o.type === 'Claim' && !seen.has(o.name));
  const banner = a.extracted_from
    ? `<div class="banner"><b>An extraction.</b> This presents the reasoning of ${esc((a.authors || []).slice(0, 3).join(', '))}${(a.authors || []).length > 3 ? ' et al.' : ''} as read out of <a href="#" data-addr="${esc(a.extracted_from)}">their publication</a> by <b>${esc(a.published_by)}</b>. The Claims are the authors'; the selection and wording are the extractor's, and the authors have not reviewed it.</div>`
    : `<div class="banner"><b>An investigator's Argument.</b> The Claims and the verdict are those of ${esc((a.authors || [a.published_by]).join(', '))}. No expert has reviewed them.</div>`;
  return `<div class="eyebrow">Argument</div><h1>${esc(a.title || a.name)}</h1>${banner}${metaHTML(ctx)}`
    + (a.purpose ? `<div class="eyebrow">The question</div>${prose(a.purpose)}` : '')
    + `<details class="verdict"${EVIDENCE_FIRST ? '' : ' open'}><summary>${a.extracted_from ? "The authors' conclusion, as extracted" : "The investigator's verdict"} <span class="muted small">— read the evidence below first, then open this to compare</span></summary>${EVIDENCE_FIRST ? '<div data-verdict></div>' : verdictHTML(a)}</details>`
    + `<h2>The reasoning, claim by claim</h2><p class="muted small">Start at ${esc(a.primary_claim)}. Each Claim opens to show what it rests on: evidence cited from a source or data, assumptions that are stated but not shown, and further Claims.</p>${tree}`
    + (stray.length ? `<h2>Claims not reached from the primary Claim</h2>${stray.map((c) => claim(c, 1)).join('')}` : '')
    + otherProps(a, ['purpose', 'verdict', 'rationale', 'extracted_from']);
}
function publicationPage(ctx, focus) {
  const a = ctx.doc.artifact, text = typeof a.text === 'string' ? a.text : '';
  const parts = text.split(/\n\n+/).filter((p) => p.trim());
  return `<div class="eyebrow">Publication</div><h1>${esc(a.title || a.label || a.name)}</h1>`
    + `<div class="banner"><b>Not the article.</b> This holds only selected passages, enough to check each citation made of it. Absence of a statement here does not show its absence from the source.</div>${metaHTML(ctx)}`
    + contentObjects(ctx.doc)
    + (parts.length ? `<div class="eyebrow">Text held</div>${parts.map((p) => `<div class="passage${focus && p.includes(focus) ? ' focus' : ''}">${focus && p.includes(focus) ? esc(p).replace(esc(focus), `<mark>${esc(focus)}</mark>`) : esc(p)}</div>`).join('')}` : '')
    + otherProps(a, ['text']);
}
function modelPage(ctx) {
  const a = ctx.doc.artifact, net = network(a.network);
  return `<div class="eyebrow">Model</div><h1>${esc(a.title || a.name)}</h1>${metaHTML(ctx)}${a.description ? prose(a.description) : ''}`
    + (net ? diagram(net, ctx.name) + `<h2>The steps</h2><p class="muted small">Each edge names the Argument that justifies it. Read the status: an edge may be drawn to mark a step that is unresolved.</p><ul class="list">${net.edges.map((e) => `<li id="o-edge-${esc(e.id)}">${edgeHTML(net, e)}</li>`).join('')}</ul>` : '')
    + contentObjects(ctx.doc) + otherProps(a, ['description', 'justifying_arguments']);
}
function genericPage(ctx) {
  const a = ctx.doc.artifact;
  return `<div class="eyebrow">${esc(a.type)}</div><h1>${esc(a.title || a.label || a.name)}</h1>${metaHTML(ctx)}${a.description ? prose(a.description) : ''}${contentObjects(ctx.doc)}${otherProps(a, ['description'])}`;
}

async function citedBy(ctx) {
  const all = await Promise.all([...ctx.coll.members.keys()].filter((n) => n !== ctx.name).map((n) => member(ctx.coll, n).catch(() => null)));
  const hits = all.filter((m) => m && JSON.stringify(m.doc).includes('@' + ctx.name));
  if (!hits.length) return '';
  return `<div class="eyebrow">Cited in this collection by</div><p>${hits.map((m) => `<a href="${linkTo(m)}">${esc(m.doc.artifact.title || m.name)}</a>`).join('<br>')}</p>`;
}

async function showArtifact(coll, name, obj) {
  if (!coll.members.has(name)) { $main.innerHTML = `<div class="error">This collection has no member named ${esc(name)}.</div><p><a href="${hereLink(coll.url)}">Back to the collection</a></p>`; return; }
  const ctx = await member(coll, name), a = ctx.doc.artifact;
  document.title = `${a.title || name} · SAX reader`;
  $crumbs.innerHTML = `/ <a href="${hereLink(coll.url)}">${esc(coll.title)}</a>`;
  const page = a.type === 'Argument' ? argumentPage(ctx, obj) : a.type === 'ScientificPublication' ? publicationPage(ctx, obj) : a.type === 'Model' ? modelPage(ctx) : genericPage(ctx);
  const warn = ctx.match === false ? `<div class="error"><b>These bytes do not match the digest in the Manifest.</b> What follows is not the file the collection lists (declared ${esc(ctx.declared)}, fetched ${esc(ctx.digest)}).</div>` : '';
  $main.innerHTML = warn + page + originHTML(coll.entry) + '<div id="citedby"></div>';
  wire(ctx);
  // Evidence first: the verdict's text is put into the page only when the reader opens it.
  const vd = $main.querySelector('details.verdict');
  if (vd) vd.addEventListener('toggle', () => { const slot = vd.querySelector('[data-verdict]'); if (vd.open && slot) { slot.outerHTML = verdictHTML(a); wire(ctx, vd); } });
  const focusEl = obj && document.getElementById('o-' + obj);
  if (focusEl) { focusEl.classList.add('focus'); for (let p = focusEl.parentElement; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true; focusEl.scrollIntoView({ block: 'center' }); }
  else window.scrollTo(0, 0);
  const marked = document.querySelector('.passage.focus'); if (marked && !focusEl) marked.scrollIntoView({ block: 'center' });
  for (const box of $main.querySelectorAll('[data-cite]')) citationHTML(ctx, box.dataset.cite).then((h) => { box.innerHTML = h; wire(ctx, box); const lv = box.querySelector('.late-verdict'); if (lv) lv.addEventListener('toggle', () => { if (lv.open) lv.querySelector('blockquote').innerHTML = prose(lateVerdicts.get(box.dataset.cite)); }); });
  const current = document.getElementById('citedby');
  citedBy(ctx).then((h) => { const c = document.getElementById('citedby'); if (c && c === current) c.innerHTML = h; });
}

// Links written as addresses are resolved when clicked, so that a link into another collection opens that collection.
function wire(ctx, root = $main) {
  for (const a of root.querySelectorAll('a[data-addr]')) a.addEventListener('click', async (ev) => {
    ev.preventDefault();
    const r = await resolve(ctx, a.dataset.addr);
    if (!r.error && !r.publisher && (r.target.match === false || r.nameOk === false || r.idOk === false)) r.error = 'unresolved: the target fails its digest, name or collection check';
    if (r.error || r.publisher) { a.replaceWith(el(`<span class="chip ${r.error ? 'bad' : ''}">${esc(r.error || 'publisher ' + r.publisher.name)}</span>`)); return; }
    const q = (r.schema.match(/quote="([\s\S]*?)"(?:&nth=\d+)?$/) || [])[1];
    const obj = r.target.doc.artifact.type === 'Argument' ? r.segs[0] : q || r.schema.split('.')[0] || undefined;
    location.href = linkTo(r.target, obj && obj !== 'verdict' ? obj : undefined);
  });
}

async function showCollection(coll) {
  document.title = `${coll.title} · SAX reader`;
  $crumbs.textContent = '';
  const ms = await Promise.all([...coll.members.keys()].map((n) => member(coll, n).catch((e) => ({ name: n, error: e.message }))));
  const ok = ms.filter((m) => !m.error), bad = ms.filter((m) => m.error || m.match !== true);
  const args = ok.filter((m) => m.doc.artifact.type === 'Argument');
  const citedArgs = new Set();
  for (const m of args) for (const o of m.doc.objects || []) if (o.type === 'Ground') { const n = splitAddress(o.citation).name; if (n !== m.name) citedArgs.add(n); }
  const tops = args.filter((m) => !citedArgs.has(m.name));
  const item = (m) => { const a = m.doc.artifact; return `<li><h3><a href="${hereLink(coll.url, m.name)}">${esc(a.title || a.label || m.name)}</a></h3>`
    + (a.type === 'Argument' ? `<div class="line">${esc(first(a.purpose || ''))}</div><details class="fold" ${EVIDENCE_FIRST ? '' : 'open'} data-late="${esc(m.name)}"><summary>${a.extracted_from ? "Authors' conclusion" : 'Verdict'}</summary><div class="line"></div></details>` : `<div class="line">${esc(first(a.description || a.label || ''))}</div>`)
    + `<div class="line small mono">${esc(m.name)} ${m.match === false ? '<span class="chip bad">digest mismatch</span>' : ''}</div></li>`; };
  const groups = [...new Set([...TYPE_ORDER, ...ok.map((m) => m.doc.artifact.type)])].map((t) => [t, ok.filter((m) => m.doc.artifact.type === t)]).filter(([, l]) => l.length);
  $main.innerHTML = `<div class="eyebrow">Collection</div><h1>${esc(coll.title)}</h1>${coll.entry && coll.entry.question ? `<p class="question">${esc(coll.entry.question)}</p>` : ''}${coll.man.description ? prose(coll.man.description) : ''}${originHTML(coll.entry)}`
    + `<dl class="meta"><dt>Published by</dt><dd>${esc(coll.man.published_by || '')}${coll.man.created ? ', ' + esc(coll.man.created) : ' <span class="chip warn">unpublished submission</span>'}</dd>`
    + `<dt>Identifier</dt><dd class="mono">${esc(coll.man.collection_id)}</dd><dt>Manifest</dt><dd><a href="${esc(coll.url)}">raw JSON ↗</a> ${coll.checked ? '<span class="chip ok">Manifest matches catalog digest</span>' : '<span class="chip warn">Manifest digest not checked</span>'} `
    + (bad.length ? `<span class="chip bad">${bad.length} of ${ms.length} files could not be verified</span>` : `<span class="chip ok">all ${ms.length} files match their Manifest digests</span>`) + '</dd></dl>'
    + '<div class="banner">Unreviewed working drafts, built by AI agents. Read the evidence before the verdicts.</div>'
    + (tops.length && args.length > 1 ? `<h2>Where to start</h2><p class="muted small">${tops.length === 1 ? 'This Argument draws on the others.' : 'These Arguments are not cited by any other here; the rest support them.'}</p><ul class="list">${tops.map(item).join('')}</ul>` : '')
    + groups.map(([t, l]) => `<h2>${esc(TYPE_LABEL[t] || t)} <span class="muted small">${l.length}</span></h2><ul class="list">${l.map(item).join('')}</ul>`).join('')
    + ms.filter((m) => m.error).map((m) => `<div class="error">${esc(m.name)}: ${esc(m.error)}</div>`).join('');
  for (const d of $main.querySelectorAll('details[data-late]')) d.addEventListener('toggle', () => { if (d.open) d.querySelector('.line').textContent = first(ok.find((m) => m.name === d.dataset.late).doc.artifact.verdict, 400); });
}

async function showCatalog() {
  document.title = 'SAX reader';
  const cat = (await load(new URL('../catalog.json', location.href).href)).doc;
  const block = async (title, list, note) => {
    const items = await Promise.all(list.map(async (e) => { try { const c = await collection(e.manifest); return `<li><h3><a href="${hereLink(e.manifest)}">${esc(e.title || c.man.title || e.id)}</a></h3><div class="line">${esc(e.question || c.man.description || '')}</div><div class="line small mono">${esc(e.id)}</div></li>`; } catch (x) { return `<li>${esc(e.id)} <span class="chip bad">${esc(x.message)}</span></li>`; } }));
    return `<h2>${title}</h2><p class="muted small">${note}</p><ul class="list">${items.join('')}</ul>`;
  };
  $main.innerHTML = '<div class="eyebrow">SAX reader</div><h1>Read a collection</h1>'
    + '<p>Each collection is a set of files in a public repository, pinned to one revision. The reader shows every Claim with what it rests on, shows each cited passage or data cell in place, and recomputes the digest of every file it fetches.</p>'
    + '<ol class="steps"><li>Open an investigation and read the evidence under each Claim before its verdict.</li><li>Follow a citation into the library to see the passage in the text held, and from there go to the source.</li><li>Where a chip is amber or red, the reader could not confirm something; it says what.</li></ol>'
    + await block('Investigations', cat.investigations || [], 'A question, the evidence gathered for it, and the investigator\'s judgment.')
    + await block('Library', cat.sources || [], 'One collection per source: selected passages and the Argument extracted from them.')
    + '<h2>Any other collection</h2><form id="open"><input name="m" size="60" placeholder="https://…/manifest.json" aria-label="Manifest URL" style="font:inherit;padding:8px;max-width:100%"> <button style="font:inherit;padding:8px 14px">Open</button></form>';
  document.getElementById('open').addEventListener('submit', (ev) => { ev.preventDefault(); const m = ev.target.m.value.trim(); if (m) location.href = hereLink(m); });
}

async function route() {
  try {
    if (!MANIFEST) return await showCatalog();
    const coll = await collection(new URL(MANIFEST, location.href).href);
    const h = new URLSearchParams(location.hash.slice(1));
    if (h.get('a')) await showArtifact(coll, h.get('a'), h.get('o') || undefined);
    else await showCollection(coll);
  } catch (e) {
    $main.innerHTML = `<div class="error"><b>The reader could not load this.</b> ${esc(e.message)}</div><p class="muted">A Manifest must be public and served with cross-origin access, as raw.githubusercontent.com does.</p>`;
  }
}
window.addEventListener('hashchange', route);
route();
