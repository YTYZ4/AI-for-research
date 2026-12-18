import { unzipSync, zipSync, strToU8, strFromU8 } from './fflate.js';
const encode = (s) =>
  s
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g, '');
function word(text) {
  const paras = text
    .split('\n')
    .map((line, i) => {
      const title = !i || /^#+ /.test(line);
      return (
        '<w:p><w:r><w:rPr>' +
        (title ? '<w:b/><w:color w:val="173B69"/><w:sz w:val="30"/>' : '<w:sz w:val="22"/>') +
        '</w:rPr><w:t xml:space="preserve">' +
        encode(line.replace(/^#+ /, '')) +
        '</w:t></w:r></w:p>'
      );
    })
    .join('');
  return zipSync({
    '[Content_Types].xml': strToU8(
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
    ),
    '_rels/.rels': strToU8(
      '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
    ),
    'word/document.xml': strToU8(
      '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' +
        paras +
        '</w:body></w:document>',
    ),
  });
}
export function download(ext, lines, name, format) {
  const text = '# ' + lines.join('\n\n');
  if (ext === 'pdf') {
    const sheet = document.createElement('article');
    sheet.id = 'print';
    sheet.className = 'answer';
    sheet.innerHTML = format(text);
    for (const chart of document.querySelectorAll('#work .plot,#work .chart'))
      sheet.append(chart.cloneNode(true));
    document.body.append(sheet);
    window.print();
    sheet.remove();
    return;
  }
  const doc = ext === 'docx',
    a = document.createElement('a');
  a.download = '学习单-' + name + '.' + ext;
  a.href = URL.createObjectURL(
    new Blob([doc ? word(text) : text], {
      type: doc
        ? 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        : 'text/markdown;charset=utf-8',
    }),
  );
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 3000);
}
const limit = '文件过大，请保留 5000 行、100 列以内的小表格。';
function csv(s) {
  const rows = [];
  let row = [],
    v = '',
    quoted = false;
  for (let i = 0; i <= s.length; i++) {
    const ch = s[i];
    if (ch === '"') {
      if (quoted && s[i + 1] === '"') {
        v += '"';
        i++;
      } else quoted = !quoted;
    } else if (!quoted && (ch === ',' || ch === '\n' || ch === '\r' || ch === undefined)) {
      row.push(v);
      v = '';
      if (row.length > 100 || rows.length > 5000) throw Error(limit);
      if (ch !== ',') {
        if (row.some((x) => x.trim())) rows.push(row);
        row = [];
        if (ch === '\r' && s[i + 1] === '\n') i++;
      }
    } else v += ch;
  }
  if (quoted) throw Error('引号不成对，请检查 CSV。');
  return rows;
}
function excel(bytes) {
  let size = 0;
  const entries = unzipSync(bytes, {
    filter: (f) => {
      if (
        !/^xl\/(sharedStrings|worksheets\/sheet\d+|workbook|_rels\/workbook\.xml\.rels)($|\.xml$)/.test(
          f.name,
        )
      )
        return false;
      if ((size += f.originalSize) > 8000000) throw Error(limit);
      return true;
    },
  });
  function xml(name) {
    const s = strFromU8(entries['xl/' + name]);
    if (/<!DOCTYPE/i.test(s)) throw Error('不支持此工作簿');
    const doc = new DOMParser().parseFromString(s, 'application/xml');
    if (doc.querySelector('parsererror')) throw Error('工作簿格式无效');
    return doc;
  }
  const id = xml('workbook.xml').querySelector('sheet').getAttribute('r:id');
  const target = [...xml('_rels/workbook.xml.rels').querySelectorAll('Relationship')]
    .find((r) => r.getAttribute('Id') === id)
    .getAttribute('Target')
    .replace(/^\/?xl\//, '');
  const strings = entries['xl/sharedStrings.xml']
    ? [...xml('sharedStrings.xml').querySelectorAll('si')].map((t) => t.textContent)
    : [];
  const rows = [];
  for (const r of xml(target).querySelectorAll('row')) {
    const row = [];
    for (const c of r.querySelectorAll('c')) {
      const ref = c.getAttribute('r')?.match(/^[A-Z]+/)?.[0];
      const n = ref ? [...ref].reduce((a, b) => 26 * a + b.charCodeAt(0) - 64, 0) - 1 : row.length;
      if (n >= 100 || rows.length > 5000) throw Error(limit);
      const type = c.getAttribute('t'),
        v = c.querySelector('v')?.textContent ?? '';
      row[n] = type === 's' ? strings[+v] : type === 'inlineStr' ? c.querySelector('is')?.textContent : v;
    }
    if (row.some((x) => x?.trim())) rows.push(row);
  }
  return rows;
}
export async function readTable(file) {
  if (file.size > 2000000) throw Error(limit);
  const rows = /\.xlsx$/i.test(file.name)
    ? excel(new Uint8Array(await file.arrayBuffer()))
    : csv(await file.text());
  if (!rows.length) throw Error('没有可读取的数据。');
  const header = rows[0].every((x) => !x?.trim() || !Number.isFinite(+x)) ? rows.shift() : [];
  const num = (x) => (x?.trim() && Number.isFinite(+x) ? +x : null);
  const cols = Array.from({ length: Math.max(...rows.map((r) => r.length), 0) }, (_, i) => ({
    name: (header[i] || '列 ' + (i + 1)).slice(0, 40),
    values: rows.map((r) => num(r[i])),
  })).filter((c) => c.values.some((v) => v != null));
  if (!cols.length) throw Error('需要至少一列数值。');
  cols.unshift({ name: '行序号', values: rows.map((_, i) => i + 1) });
  return cols;
}
