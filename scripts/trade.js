// Trade-site helper for the Claude app's built-in browser (not for cloud sessions: Cloudflare blocks them).
// Open https://www.pathofexile.com/trade2/search/poe2/<League> in the browser pane, then run this file's text
// with the pane's JavaScript tool. It defines three functions on window and returns their names.
// Tested 2026-12-10 on Standard: no login and no bot check were needed.
//
//   await tradeStats(/Spirit$|Melee Skills/)        -> [[id, text, group]] stat ids for search filters
//   await tradeSearch("Standard", query, 10)        -> {total, items:[{price, base, ilvl, implicit, mods, props}]}
//   await tradeRate("Standard", "exalted", "divine") -> the cheapest online "have -> want" exchange offers
//
// query is the trade API's own JSON, e.g. an amulet with +3 Melee and 30+ Spirit, cheapest first:
//   {query:{status:{option:'online'},filters:{type_filters:{filters:{category:{option:'accessory.amulet'}}}},
//    stats:[{type:'and',filters:[{id:'explicit.stat_9187492',value:{min:3}},{id:'explicit.stat_3981240776',value:{min:30}}]}]},
//    sort:{price:'asc'}}
// Weapons by physical DPS: filters.equipment_filters.filters.pdps = {min: 600}; category 'weapon.warstaff'.
// Keep it to a few searches per question: the site rate-limits and can lock searches for minutes.
(() => {
  const clean = s => String(s).replace(/\[([^\]|]+)\|([^\]]+)\]/g, '$2').replace(/\[([^\]]+)\]/g, '$1');
  const mods = a => (a || []).map(x => clean(typeof x === 'string' ? x : x.description));
  const wait = ms => new Promise(r => setTimeout(r, ms));
  window.tradeStats = async (re) => {
    const d = await fetch('/api/trade2/data/stats').then(r => r.json());
    const out = [];
    for (const g of d.result) for (const e of g.entries) if (re.test(e.text)) out.push([e.id, e.text, g.label]);
    return out;
  };
  window.tradeSearch = async (league, q, n = 10) => {
    const r = await fetch('/api/trade2/search/poe2/' + encodeURIComponent(league), {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(q) });
    const j = await r.json();
    if (!j.result) return { error: j };
    const ids = j.result.slice(0, Math.min(n, 10));
    if (!ids.length) return { total: j.total, items: [] };
    await wait(1200);
    const f = await fetch('/api/trade2/fetch/' + ids.join(',') + '?query=' + j.id).then(r => r.json());
    return { total: j.total, items: f.result.map(x => ({
      price: x.listing.price ? x.listing.price.amount + ' ' + x.listing.price.currency : null,
      base: x.item.typeLine, ilvl: x.item.ilvl, implicit: mods(x.item.implicitMods).join(' | '),
      mods: [...mods(x.item.explicitMods), ...mods(x.item.fracturedMods).map(s => '{fractured}' + s),
             ...mods(x.item.desecratedMods).map(s => '{desecrated}' + s), ...mods(x.item.craftedMods).map(s => '{crafted}' + s),
             ...mods(x.item.runeMods).map(s => '{rune}' + s)].join(' | '),
      props: (x.item.properties || []).map(p => clean(p.name) + ':' + (p.values || []).map(v => v[0]).join('/')).join('; ') })) };
  };
  window.tradeRate = async (league, have, want) => {
    const ex = await fetch('/api/trade2/exchange/poe2/' + encodeURIComponent(league), {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: { status: { option: 'online' }, have: [have], want: [want] }, sort: { have: 'asc' }, engine: 'new' }) })
      .then(r => r.json());
    return Object.values(ex.result || {}).slice(0, 10).map(o => o.listing.offers.map(of =>
      of.exchange.amount + ' ' + of.exchange.currency + ' -> ' + of.item.amount + ' ' + of.item.currency).join('; '));
  };
  return ['tradeStats', 'tradeSearch', 'tradeRate'];
})();
