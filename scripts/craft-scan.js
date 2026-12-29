// Prices many "good pair + guaranteed finisher" crafts on the trade site. Paste into the JavaScript tool of a Claude in
// Chrome tab that shows https://www.pathofexile.com/trade2/search/poe2/<League>, then paste the call that
// `python3 -I scripts/craft_scan.py plan <sets>` prints. How to use it: docs/crafting/finding-crafts.md
//   craftScan({league, rates, sets})  starts in the background and returns at once
//   craftRows()                       progress and rows so far
//   await craftGone(["key", ...])     15 minutes or later: how many of the 20 cheapest finished ones have left the site
// Search first for the finished item; the base is only priced when the finished one is worth it. It runs
// at full speed (Eric's choice), pauses only when one more request would hit a site limit, and stops on any odd answer.
// Do not run craftGone, or search by hand a lot, while a scan runs: together they hit the limit on 2026-12-28 (429).
(() => {
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const S = window.craftState = { rows: [], ids: (window.craftState || {}).ids || {}, left: 0, stop: null };
  const x = id => ({ id: 'explicit.stat_' + id }), made = id => ({ id: 'crafted.stat_' + id });
  const some = kind => ({ id: 'pseudo.pseudo_number_of_' + kind + '_mods', value: { min: 1 } });
  const ask = async (url, body) => {
    const r = await fetch(url, body && { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    if (!r.ok || !/json/.test(r.headers.get('content-type') || ''))
      throw new Error('site answered ' + r.status + ', stopped; wait at least ' + (r.headers.get('retry-after') || 1800) + ' s');
    // Limits exist per address and per account, as "count:seconds:penalty". Eric's own searches count toward both.
    for (const rule of (r.headers.get('x-rate-limit-rules') || 'Ip').split(',')) {
      const name = 'x-rate-limit-' + rule.trim().toLowerCase();
      const max = (r.headers.get(name) || '').split(','), now = (r.headers.get(name + '-state') || '').split(',');
      for (let i = 0; i < now.length; i++) {
        const [most, seconds] = (max[i] || '').split(':').map(Number);
        if (+now[i].split(':')[0] >= most - 1) await wait(Math.min(seconds, 60) * 1000);
      }
    }
    return r.json();
  };
  const query = (type, stats) => ({ query: { status: { option: 'securable' }, type, stats,
    filters: { type_filters: { filters: { rarity: { option: 'rare' } } }, misc_filters: { filters: { corrupted: { option: 'false' } } } } },
    sort: { price: 'asc' } });
  // Prices in exalted at the 1st, 3rd, 5th, 10th and 15th cheapest listing, with their age in hours.
  const price = async (league, rates, q) => {
    const j = await ask('/api/trade2/search/poe2/' + encodeURIComponent(league), q);
    const ids = [0, 2, 4, 9, 14].map(i => j.result[i]).filter(Boolean);
    await wait(3000);
    const f = ids.length ? (await ask('/api/trade2/fetch/' + ids.join(',') + '?query=' + j.id)).result.filter(Boolean) : [];
    await wait(2500);
    return { total: j.total, ids: j.result, ex: f.map(i => Math.round(i.listing.price.amount * (rates[i.listing.price.currency] || 0))),
      age: f.map(i => Math.round((Date.now() - new Date(i.listing.indexed)) / 36e4) / 10) };
  };
  window.craftScan = ({ league, rates, sets }) => {
    // One job per pair of good modifiers in a set.
    const jobs = sets.flatMap(([name, type, finisher, add, side, cost, good]) => {
      const g = Object.entries(good);
      return g.flatMap(([an, a], i) => g.slice(i + 1).map(([bn, b]) => [`${name}: ${an} + ${bn} | ${type} | ${finisher}`,
        type, add, side, cost, a, b]));
    });
    S.stop = null; S.left = jobs.length;
    (async () => {
      for (const [key, type, add, side, cost, a, b] of jobs) {
        const done = await price(league, rates, query(type, [{ type: 'and', filters: [x(a), x(b)] },
          { type: 'count', value: { min: 1 }, filters: [x(add), made(add)] }]));
        const row = { key, cost, sold: done.total, sell: done.ex, age: done.age };
        S.ids[key] = { time: Date.now(), ids: done.ids.slice(0, 20) };
        if ((done.ex[2] || 0) > cost + 30) {
          const base = await price(league, rates, query(type, [
            { type: 'and', filters: [x(a), x(b), { id: 'pseudo.pseudo_number_of_' + side + '_mods', value: { min: 2 } }] },
            { type: 'not', filters: [x(add), some('crafted'), some('fractured')] }]));
          row.bases = base.total; row.buy = base.ex;
        }
        S.rows.push(row); S.left--;
      }
    })().catch(e => { S.stop = String(e.message || e); });
    return jobs.length + ' crafts, up to about ' + Math.ceil(jobs.length * 13 / 60) + ' minutes';
  };
  // One line per craft, in pieces under 1,000 characters: the browser tool cuts longer strings.
  window.craftRows = (from = 0) => S.rows.slice(from).map(r => [r.key, r.cost, r.sold, r.sell, r.age, r.bases || '', r.buy || ''].join('~'))
    .reduce((out, line) => (out.at(-1).length + line.length > 900 ? out.push(line) : out[out.length - 1] += '\n' + line, out),
      ['left ' + S.left + (S.stop ? ', stopped: ' + S.stop : '')]);
  window.craftGone = async keys => {
    const out = {};
    for (const k of keys) {
      const w = S.ids[k]; let gone = 0;
      for (let i = 0; i < w.ids.length; i += 10) {
        gone += (await ask('/api/trade2/fetch/' + w.ids.slice(i, i + 10).join(','))).result.filter(r => r && r.gone).length;
        await wait(3000);
      }
      out[k] = { gone, of: w.ids.length, minutes: Math.round((Date.now() - w.time) / 6e4) };
    }
    return JSON.stringify(out);
  };
  return 'craftScan, craftRows, craftGone ready';
})();
