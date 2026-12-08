// 요금 계산 회귀 검사: 지금 작업본의 compute()가 이전 버전(git 태그/커밋)과 같은 결과를 내는지 무작위로 비교
//   node scripts/compare_compute.js v1.0.11 [건수]
const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.join(__dirname, '..');
const ref = process.argv[2] || 'HEAD';
const N = +(process.argv[3] || 5000);

function load(read) {
  const store = {};
  const win = { localStorage: { getItem: (k) => store[k] ?? null, setItem: (k, v) => { store[k] = v; }, removeItem: (k) => { delete store[k]; } } };
  const ctx = { window: win, localStorage: win.localStorage, document: { addEventListener() {} }, console };
  win.window = win;
  vm.createContext(ctx);
  vm.runInContext(read('www/rates.js'), ctx);
  vm.runInContext(read('www/app.js'), ctx);
  return { compute: win.cph.compute, tariff: win.cph.tariff };
}
const oldApp = load((f) => execSync(`git show ${ref}:${f}`, { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 26 }));
const newApp = load((f) => fs.readFileSync(path.join(ROOT, f), 'utf8'));

let seed = 7;
const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const pick = (a) => a[Math.floor(rnd() * a.length)];
const ids = newApp.tariff.discounts.map((d) => d.id);
let fail = 0;
for (let n = 0; n < N; n++) {
  const q = {
    volume: Math.floor(rnd() * 11), years: pick([0, 1, 3]),
    checked: ids.filter(() => rnd() < 0.3), oneSpec: { easy: Math.floor(rnd() * 6) },
    steps: { special: pick([0, 50, 100, 150, 200]), small: pick([0, 50, 100, 150, 200]) },
    opt15: rnd() < 0.5, manual: rnd() < 0.3,
    manualRates: rnd() < 0.3 ? { 1: 2000 + Math.floor(rnd() * 1000), 15: 4000 } : {},
    qty: Array.from({ length: 6 }, () => (rnd() < 0.5 ? Math.floor(rnd() * 500) : 0))
  };
  const a = oldApp.compute(q), b = newApp.compute(q);
  const pick2 = (r) => JSON.stringify([r.rows.map((x) => [x.key, x.base, x.disc, x.final]), r.inLimit, r.outLimit, r.limit, r.over, r.avg2, r.avg5, r.applied.map((x) => [x.name, x.amount])]);
  if (pick2(a) !== pick2(b)) { if (fail++ < 3) console.log('다름', JSON.stringify(q), '\n 이전', pick2(a), '\n 지금', pick2(b)); }
}
console.log(`${N - fail}/${N} 같음 (기준: ${ref})`);
process.exit(fail ? 1 : 0);
