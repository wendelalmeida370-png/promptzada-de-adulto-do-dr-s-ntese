// plano-pdf: a plan of planos/ (Markdown) made a PDF for the owner to read — planos/pdf/estilo.css, A4, the pictures of the text and, when a
// picture is given, a cover with it, the plan's title and its maxim over it. No library: the Markdown of our plans is headings, paragraphs,
// lists, tables, quotes, code, pictures alone on a line, bold, italic, `code` and links.
//   bash qa/navegador.sh node tools/plano-pdf.js planos/natureza-sublime.md planos/pdf/natureza-sublime.pdf [capa.jpg]
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); const fs = require('fs'), path = require('path');
const [md, pdf, capa] = process.argv.slice(2); if (!md || !pdf) { console.log('plano-pdf ENTRADA.md SAIDA.pdf [CAPA.jpg]'); process.exit(2); }
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); const dir = path.dirname(path.resolve(md));
const mime = f => (/\.png$/i.test(f) ? 'image/png' : 'image/jpeg'); const dado = f => `data:${mime(f)};base64,${fs.readFileSync(f).toString('base64')}`;
// (code first, kept apart, so nothing inside it is read as a mark; a link to a file of the repository is only its text in a PDF)
const linha = s => { const C = []; s = esc(s).replace(/`([^`]+)`/g, (_, c) => { C.push(c); return `\u0001${C.length - 1}\u0002`; });
  s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, t, u) => (/^https?:/.test(u) ? `<a href="${u}">${t}</a>` : t)).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>').replace(/(^|[^*])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>');
  return s.replace(/\u0001(\d+)\u0002/g, (_, i) => `<code>${C[+i]}</code>`); };
function html(txt) {
  const L = txt.replace(/\r/g, '').split('\n'), out = []; let i = 0; const vazia = s => !s.trim(); const bloco = s => /^(#{1,4} |\s*[-*] |\s*\d+\. |>|\||```|!\[)/.test(s);
  while (i < L.length) {
    const s = L[i]; if (vazia(s)) { i++; continue; }
    if (/^```/.test(s)) { const b = []; i++; while (i < L.length && !/^```/.test(L[i])) b.push(L[i++]); i++; out.push(`<pre>${esc(b.join('\n'))}</pre>`); continue; }
    let m = /^(#{1,4}) (.*)$/.exec(s); if (m) { out.push(`<h${m[1].length}>${linha(m[2])}</h${m[1].length}>`); i++; continue; }
    m = /^!\[([^\]]*)\]\(([^)]+)\)\s*$/.exec(s); if (m) { const f = path.resolve(dir, m[2]); out.push(`<figure><img src="${dado(f)}">${m[1] ? `<figcaption>${linha(m[1])}</figcaption>` : ''}</figure>`); i++; continue; }
    if (/^>/.test(s)) { const b = []; while (i < L.length && /^>/.test(L[i])) b.push(L[i++].replace(/^> ?/, '')); out.push(`<blockquote>${html(b.join('\n'))}</blockquote>`); continue; }
    if (/^\|/.test(s)) { const b = []; while (i < L.length && /^\|/.test(L[i])) b.push(L[i++]); const cel = r => r.replace(/^\||\|\s*$/g, '').split(/(?<!\\)\|/).map(c => linha(c.trim().replace(/\\\|/g, '|')));
      const tem = b[1] && /^\|[\s:|-]+$/.test(b[1]); const H = tem ? cel(b[0]) : null, R = b.slice(tem ? 2 : 0).map(cel); const cab = H && H.some(c => c) ? `<thead><tr>${H.map(c => `<th>${c}</th>`).join('')}</tr></thead>` : '';
      out.push(`<table${R.length <= 14 ? ' class="junta"' : ''}>${cab}<tbody>${R.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table>`); continue; }
    m = /^(\s*)([-*]|\d+\.) /.exec(s); if (m) { const tag = /\d/.test(m[2]) ? 'ol' : 'ul', it = []; const re = /^(\s*)([-*]|\d+\.) (.*)$/;
      while (i < L.length && !vazia(L[i])) { const q = re.exec(L[i]); if (q) it.push({ n: q[1].length, t: q[3] }); else if (it.length && !/^#/.test(L[i])) it[it.length - 1].t += ' ' + L[i].trim(); else break; i++; }
      let h = `<${tag}>`, dentro = false; const n0 = it[0].n; for (const q of it) { if (q.n > n0 && !dentro) { h += '<ul>'; dentro = true; } else if (q.n <= n0 && dentro) { h += '</ul>'; dentro = false; } h += `<li>${linha(q.t)}</li>`; } out.push(h + (dentro ? '</ul>' : '') + `</${tag}>`); continue; }
    const b = [s]; i++; while (i < L.length && !vazia(L[i]) && !bloco(L[i])) b.push(L[i++]); out.push(`<p>${linha(b.join(' '))}</p>`);
  }
  return out.join('\n');
}
(async () => {
  let txt = fs.readFileSync(md, 'utf8'); const css = fs.readFileSync(path.join(__dirname, '..', 'planos', 'pdf', 'estilo.css'), 'utf8'); let frente = '';
  if (capa) { const t = /^# (.*)$/m.exec(txt), mx = /^\*\*A máxima:\*\* ([\s\S]*?)\n\n/m.exec(txt); txt = txt.replace(/^# .*\n/m, ''); const [a, ...r] = (t ? t[1] : '').split(' — ');
    frente = `<section class="capa" style="background-image:url(${dado(capa)})"><div><small>God of the Ant Farm</small><b>${esc(a)}</b><span>${esc(r.join(' — '))}</span>${mx ? `<p>${linha(mx[1].replace(/\n/g, ' '))}</p>` : ''}</div></section>`; }
  const pagina = `<!doctype html><meta charset="utf-8"><style>${css}
    pre { font-family: "DejaVu Sans Mono", monospace; font-size: 7.6pt; line-height: 1.35; background: #f4ecdc; padding: 8px 10px; border-radius: 4px; white-space: pre-wrap; }
    blockquote { margin: 10px 0; padding: 2px 14px; border-left: 3px solid #c8962a; background: #fbf6ea; } a { color: #6b3a12; } h3 { font-size: 11.5pt; color: #6b3a12; }
    body { margin: 0; } table.junta, tr { break-inside: avoid; } h1, h2, h3 { break-after: avoid; }
    figure { margin: 12px 0 16px; page-break-inside: avoid; } figure img { display: block; width: 100%; border-radius: 4px; } figcaption { font-size: 8.8pt; font-style: italic; color: #6b5a45; margin-top: 5px; }
    @page capa { margin: 0; } .capa { page: capa; box-sizing: border-box; width: 210mm; height: 296.9mm; background-size: cover; background-position: center; display: flex; align-items: flex-end; page-break-after: always; }
    .capa div { width: 100%; padding: 60mm 18mm 20mm; background: linear-gradient(transparent, rgba(10, 8, 6, .55) 45%, rgba(10, 8, 6, .82)); color: #f6ecd8; } .capa small { display: block; font-size: 10pt; letter-spacing: .22em; text-transform: uppercase; color: #e2b661; margin-bottom: 8px; }
    .capa b { display: block; font-size: 34pt; line-height: 1.1; color: #fff6e2; } .capa span { display: block; font-size: 13pt; margin-top: 6px; color: #e9d9b8; } .capa p { font-size: 11pt; line-height: 1.5; margin: 14px 0 0; max-width: 150mm; } .capa strong { color: #ffd98a; }
  </style>${frente}${html(txt)}`;
  const b = await chromium.launch(); const p = await b.newPage(); await p.setContent(pagina, { waitUntil: 'load' }); await p.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true, format: 'A4' }); await b.close();
  console.log(`${pdf} ${(fs.statSync(pdf).size / 1048576).toFixed(2)} MB`);
})().catch(e => { console.error(e); process.exit(1); });
