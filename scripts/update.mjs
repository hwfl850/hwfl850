// Runs daily in GitHub Actions. Redraws the commit signal and swaps in a new Deep Packet prompt.
// No dependencies and no third-party widgets, so nothing here can be rate-limited by someone else's server.
import { readFile, writeFile } from 'node:fs/promises';
import vm from 'node:vm';

const USER = 'hwfl850';
const esc = s => String(s).replace(/[&<>"|]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', '|': '&#124;' })[c]);

async function weeks() {
  if (process.env.SIGNAL_FILE) return JSON.parse(await readFile(process.env.SIGNAL_FILE, 'utf8'));
  const r = await fetch('https://api.github.com/graphql', {
    method: 'POST',
    headers: { authorization: `bearer ${process.env.GITHUB_TOKEN}`, 'content-type': 'application/json' },
    body: JSON.stringify({
      query: `query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}`,
      variables: { u: USER },
    }),
  });
  const j = await r.json();
  if (!j.data?.user) throw new Error('GitHub API: ' + JSON.stringify(j.errors ?? j.message));
  return j.data.user.contributionsCollection.contributionCalendar.weeks.map(w => ({
    start: w.contributionDays[0].date,
    n: w.contributionDays.reduce((a, d) => a + d.contributionCount, 0),
  }));
}

// Each week is a wave packet whose height follows its commits. The line is all of them added together.
function signal(ws, dark) {
  const c = dark
    ? { bg: '#0d1b2a', ink: '#f8f6ef', dim: '#9fb3c8', axis: '#24384d', line: '#6ea3ff', glow: '#f7c21a' }
    : { bg: '#dfe8f1', ink: '#0d1b2a', dim: '#465a70', axis: '#b9cad9', line: '#1f55c4', glow: '#d9263a' };
  const W = 1200, H = 300, L = 48, Rt = 48, mid = 168, max = Math.max(1, ...ws.map(w => w.n));
  const X = i => L + (i + .5) * (W - L - Rt) / ws.length, step = X(1) - X(0);
  const amp = ws.map(w => w.n ? 10 + 74 * Math.sqrt(w.n / max) : 0);
  let d = '';
  for (let x = L; x <= W - Rt; x += 1.5) {
    let y = 1.2 * Math.sin(x / 9);
    ws.forEach((_, i) => { const u = (x - X(i)) / step; if (amp[i] && Math.abs(u) < 3) y += amp[i] * Math.exp(-u * u / .55) * Math.cos(u * 5.2); });
    d += `${d ? 'L' : 'M'}${x.toFixed(1)} ${(mid - Math.max(-92, Math.min(92, y))).toFixed(1)}`;
  }
  const total = ws.reduce((a, w) => a + w.n, 0), best = ws.reduce((a, w) => w.n > a.n ? w : a);
  const fmt = s => new Date(s + 'T00:00Z').toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' });
  let months = '', last = '';
  ws.forEach((w, i) => { const m = new Date(w.start + 'T00:00Z').toLocaleDateString('en-US', { month: 'short', timeZone: 'UTC' }); if (m !== last && i > 0 && i < ws.length - 1) months += `<text x="${X(i).toFixed(0)}" y="282" class="d">${m}</text>`; last = m; });
  const label = `${total} contributions in the last year. Busiest week: ${best.n}, starting ${fmt(best.start)}.`;
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${label}"><title>${label}</title><style>text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}.d{font-size:18px;fill:${c.dim}}.p{stroke-dasharray:46 954;animation:p 16s linear infinite}@keyframes p{from{stroke-dashoffset:46}to{stroke-dashoffset:-954}}@media(prefers-reduced-motion:reduce){.p{animation:none;opacity:0}}</style><rect width="${W}" height="${H}" rx="18" fill="${c.bg}"/><text x="${L}" y="50" font-size="26" font-weight="600" fill="${c.ink}">${total} contributions, drawn as a signal</text><text x="${W - Rt}" y="50" text-anchor="end" class="d">Busiest week: ${best.n}, starting ${fmt(best.start)}</text><path d="M${L} ${mid}H${W - Rt}" stroke="${c.axis}" stroke-width="1.5"/><path d="${d}" fill="none" stroke="${c.line}" stroke-width="2.6" stroke-linejoin="round"/><path class="p" pathLength="1000" d="${d}" fill="none" stroke="${c.glow}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>${months}</svg>`;
}

async function dive() {
  const src = process.env.DIVES_FILE ? await readFile(process.env.DIVES_FILE, 'utf8')
    : await fetch(`https://raw.githubusercontent.com/${USER}/deep-packet/main/data/dives.js`).then(r => { if (!r.ok) throw new Error('dives.js ' + r.status); return r.text(); });
  const window = {}; vm.runInNewContext(src, { window });
  const all = window.DP_DIVES, day = Math.floor(Date.now() / 864e5), q = all[(day * 37) % all.length];
  const tiers = [['broadcast', 'Broadcast', 10], ['tooclever', 'Too Clever', 15], ['unicast', 'Unicast', 30], ['rare', 'Rare Packet', 60], ['deep', 'Deep Packet', 85], ['gigabit', 'One in a Gigabit', 100]];
  const rows = tiers.map(([k, name, pts]) => {
    const a = q.answers.filter(x => x.t === k); if (!a.length) return '';
    const note = k === 'gigabit' && a[0].n ? `<br><sub>${esc(a[0].n)}</sub>` : '';
    return `| ${name} | ${pts} | ${a.slice(0, 6).map(x => esc(x.a)).join(', ')}${note} |`;
  }).filter(Boolean);
  return `> **${esc(q.prompt)}**\n\n<details>\n<summary>Got one? See how deep it goes</summary>\n\n| Depth | Points | Answers |\n| --- | --- | --- |\n${rows.join('\n')}\n\n</details>`;
}

const ws = await weeks();
await writeFile('assets/signal-dark.svg', signal(ws, true));
await writeFile('assets/signal-light.svg', signal(ws, false));
const readme = await readFile('README.md', 'utf8'), block = await dive();
await writeFile('README.md', readme.replace(/(<!-- dive:start -->)[\s\S]*?(<!-- dive:end -->)/, (_, a, b) => `${a}\n${block}\n${b}`));
