// Формат «ночь»: раскладка размеченных слоёв кадра. node nf_layout.js list.txt out.jsonl NPROC
// list.txt — по строке «время\tпуть SVG». Для каждого элемента с data-ck (scene | dima | cat | label | panel) — четыре угла
// его рамки на экране (getBBox × getScreenCTM: с учётом всех наездов, поворотов и масштабов) и итоговая непрозрачность.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'), path = require('path');
const [list, out, np_] = process.argv.slice(2);
const NP = parseInt(np_ || '4');
const items = fs.readFileSync(list, 'utf8').trim().split('\n').map(l => l.split('\t'));
const base = 'file://' + path.join(__dirname, 'base.html');
(async () => {
  const per = Math.ceil(items.length / NP), res = [];
  await Promise.all([...Array(NP).keys()].map(async k => {
    const a = k * per, b = Math.min(items.length, a + per);
    if (a >= b) return;
    const br = await chromium.launch();
    const p = await (await br.newContext({ viewport: { width: 1080, height: 1920 } })).newPage();
    await p.goto(base);
    for (let i = a; i < b; i++) {
      const s = fs.readFileSync(items[i][1], 'utf8');
      const r = await p.evaluate(s => {
        document.getElementById('c').innerHTML = s;
        const o = [];
        for (const el of document.querySelectorAll('[data-ck]')) {
          if (el.closest('[data-ghost]')) continue;
          let op = 1, e = el;
          while (e && e.getAttribute) { const v = e.getAttribute('opacity'); if (v !== null) op *= parseFloat(v); e = e.parentNode; }
          let bb; try { bb = el.getBBox(); } catch (x) { continue; }
          if (!bb || (bb.width === 0 && bb.height === 0)) continue;
          const m = el.getScreenCTM();
          const pts = [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]]
            .map(([x, y]) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]);
          o.push({ ck: el.getAttribute('data-ck'), n: el.getAttribute('data-n') || el.getAttribute('data-ck'), op, q: pts });
        }
        return o;
      }, s);
      res.push({ t: parseFloat(items[i][0]), els: r });
    }
    await br.close();
  }));
  fs.writeFileSync(out, res.sort((x, y) => x.t - y.t).map(x => JSON.stringify(x)).join('\n'));
})();
