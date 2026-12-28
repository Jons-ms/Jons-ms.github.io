/* Міні-ферма на головній сторінці. Малюнок карт узято з game.js гри (GPU_ART, createGpuIcon). */
(() => {
  "use strict";
  const GPU_ART = {
    starter:        { label: "GTX 1650",    fans: 2, spin: 3.2, body: "#5d676e", bodyLight: "#7b858b", bodyDark: "#39434b", fin: "#48525a", ring: "#2b3238", hub: "#6c767c", blade: "#aab4b7", led: "#d9e2e2" },
    rtx3060:        { label: "RTX 3050",   fans: 3, spin: 2.4, body: "#223146", bodyLight: "#30455f", bodyDark: "#131d2a", fin: "#1b2635", ring: "#0f1823", hub: "#2c405a", blade: "#6fa3cd", led: "#53baff" },
    rtx4090:        { label: "RTX 3060",  fans: 3, spin: 1.7, body: "#3a3328", bodyLight: "#554a36", bodyDark: "#1d1a14", fin: "#2c2619", ring: "#191610", hub: "#473c28", blade: "#c79a4e", led: "#ffd36b" },
    "blue-rtx4060": { label: "RTX 4060",   fans: 2, spin: 3.0, body: "#174a69", bodyLight: "#21698f", bodyDark: "#0b2537", fin: "#123c56", ring: "#0a1f2e", hub: "#1d5c7f", blade: "#79cdee", led: "#9be5ff" },
    "blue-rtx3070": { label: "RTX 3070",  fans: 3, spin: 2.2, body: "#13506f", bodyLight: "#1d7298", bodyDark: "#092a3f", fin: "#0f4158", ring: "#082233", hub: "#186283", blade: "#7fd6f7", led: "#b0efff" },
    "blue-rtx4070": { label: "RTX 4070", fans: 3, spin: 1.6, body: "#1b5287", bodyLight: "#2a73b4", bodyDark: "#0c2748", fin: "#164268", ring: "#0a1f38", hub: "#22608f", blade: "#8ed4ff", led: "#c7f2ff" },
    "bitc-1":       { label: "RTX 5080",   fans: 2, spin: 2.8, body: "#332b22", bodyLight: "#4b3c2c", bodyDark: "#17120d", fin: "#271f17", ring: "#15100b", hub: "#443425", blade: "#e8a654", led: "#ffc56b" },
    "bitc-2":       { label: "RTX 4090",  fans: 3, spin: 2.0, body: "#36291f", bodyLight: "#503a28", bodyDark: "#180f0a", fin: "#291e15", ring: "#160e09", hub: "#4a3423", blade: "#f2b263", led: "#ffd27e" },
    "bitc-3":       { label: "RTX 5090", fans: 3, spin: 1.4, body: "#3b2a1a", bodyLight: "#5a3f24", bodyDark: "#190f07", fin: "#2d1f12", ring: "#170e07", hub: "#513722", blade: "#ffbb63", led: "#ffe09a" }
  };
  const SVG_NS = "http://www.w3.org/2000/svg";
  let gpuIconSeed = 0;

  function svgShape(parent, name, attributes) {
    const shape = document.createElementNS(SVG_NS, name);
    Object.entries(attributes).forEach(([key, value]) => shape.setAttribute(key, String(value)));
    parent.appendChild(shape);
    return shape;
  }

  function drawGpuFan(svg, cx, cy, radius, art, wellId) {
    const fan = svgShape(svg, "g", { transform: "translate(" + cx + " " + cy + ")" });
    svgShape(fan, "circle", { cx: 0, cy: 0, r: radius + 1.6, fill: art.bodyDark });
    svgShape(fan, "circle", { cx: 0, cy: 0, r: radius + 0.4, fill: art.ring });
    svgShape(fan, "circle", { cx: 0, cy: 0, r: radius, fill: "url(#" + wellId + ")" });
    const blades = svgShape(fan, "g", { class: "gpu-fan" });
    blades.style.animationDuration = art.spin + "s";
    for (let i = 0; i < 7; i += 1) {
      svgShape(blades, "path", {
        d: "M0 -1.7 C " + (radius * 0.55) + " " + (-radius * 0.78) + ", " + (radius * 0.92) + " " + (-radius * 0.42) +
           ", " + (radius * 0.86) + " " + (radius * 0.1) + " C " + (radius * 0.5) + " " + (-radius * 0.12) +
           ", " + (radius * 0.22) + " " + (radius * 0.2) + ", 0 1.7 Z",
        fill: art.blade,
        opacity: 0.85,
        transform: "rotate(" + (i * 360 / 7) + ")"
      });
    }
    svgShape(fan, "circle", { cx: 0, cy: 0, r: radius * 0.3, fill: art.hub });
    svgShape(fan, "circle", { cx: 0, cy: 0, r: radius * 0.16, fill: art.bodyDark });
    svgShape(fan, "circle", { cx: 0, cy: -radius * 0.12, r: radius * 0.09, fill: art.led, class: "gpu-led" });
  }

  function createGpuIcon(gpu, className) {
    const art = GPU_ART[gpu?.id] || GPU_ART.starter;
    const svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("class", className);
    svg.setAttribute("viewBox", "0 0 96 56");
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", gpu?.name || art.label);
    svg.setAttribute("focusable", "false");
    const title = svgShape(svg, "title", {});
    title.textContent = gpu?.name || art.label;
    const uid = "g" + (gpuIconSeed += 1);

    const defs = svgShape(svg, "defs", {});
    const shroud = svgShape(defs, "linearGradient", { id: "shroud" + uid, x1: 0, y1: 0, x2: 0, y2: 1 });
    svgShape(shroud, "stop", { offset: 0, "stop-color": art.bodyLight });
    svgShape(shroud, "stop", { offset: 1, "stop-color": art.body });
    for (let i = 0; i < 3; i += 1) {
      const well = svgShape(defs, "radialGradient", { id: "well" + uid + i, cx: 0.5, cy: 0.4, r: 0.7 });
      svgShape(well, "stop", { offset: 0, "stop-color": art.fin });
      svgShape(well, "stop", { offset: 1, "stop-color": art.ring });
    }

    // PCIe fingers under the board.
    svgShape(svg, "rect", { x: 18, y: 44, width: 42, height: 3, fill: "#8d7230" });
    for (let x = 20; x < 58; x += 4) svgShape(svg, "rect", { x, y: 44, width: 3, height: 7, rx: 0.6, fill: "#c9a449" });

    // I/O bracket.
    svgShape(svg, "rect", { x: 2, y: 6, width: 7, height: 42, rx: 1.5, fill: "#9aa5ad" });
    svgShape(svg, "rect", { x: 3.4, y: 7.4, width: 4.2, height: 39, rx: 1, fill: "#c3ccd2" });
    [11, 20, 29, 38].forEach((y) => svgShape(svg, "rect", { x: 4.2, y, width: 2.6, height: 5.5, rx: 1, fill: "#4a545d" }));

    // Shroud with a heatsink lip and a glowing light bar.
    svgShape(svg, "rect", { x: 7, y: 9, width: 86, height: 38, rx: 4, fill: art.bodyDark });
    svgShape(svg, "rect", { x: 8, y: 8, width: 85, height: 37, rx: 4, fill: "url(#shroud" + uid + ")" });
    svgShape(svg, "rect", { x: 10, y: 40, width: 81, height: 5, rx: 1.5, fill: art.fin });
    for (let x = 12; x < 90; x += 3) svgShape(svg, "rect", { x, y: 40.5, width: 1.2, height: 4, fill: art.ring, opacity: 0.75 });
    svgShape(svg, "rect", { x: 12, y: 10, width: 77, height: 2.4, rx: 1.2, fill: art.led, class: "gpu-bar" });

    // Power connector.
    svgShape(svg, "rect", { x: 72, y: 4.5, width: 18, height: 5, rx: 1.4, fill: art.bodyDark });
    for (let x = 74; x < 89; x += 3) svgShape(svg, "rect", { x, y: 5.6, width: 2, height: 2.8, rx: 0.5, fill: art.fin });

    const centers = art.fans === 2 ? [34, 66] : [26.5, 50.5, 74.5];
    const radius = art.fans === 2 ? 14 : 11.4;
    centers.forEach((cx, i) => drawGpuFan(svg, cx, 26.5, radius, art, "well" + uid + i));
    svgShape(svg, "rect", { x: 12, y: 36.4, width: 20, height: 1.6, rx: 0.8, fill: art.led, opacity: 0.35 });
    return svg;
  }


  /* Правила з functions/lib/engine.js і market.js гри: ціни, швидкість карт, старт 490 ₴, повернення 50 % і хвилі курсу CRYP.
     Відрізняється лише час: він іде в SPEED разів швидше. Нічого не зберігається й не надсилається. */
  const CARDS = [
    { id: 'starter', name: 'GTX 1650', price: 250, rate: .02 },
    { id: 'rtx3060', name: 'RTX 3050', price: 600, rate: .06 },
    { id: 'rtx4090', name: 'RTX 3060', price: 1200, rate: .15 }
  ];
  const SPEED = 100, SLOTS = 8, START = 490, GOAL = 5000, STEP = 2.5, POINTS = 48;
  const $ = id => document.getElementById(id);
  const fmt = (n, d = 2) => n.toLocaleString('uk-UA', { minimumFractionDigits: d, maximumFractionDigits: d });
  const uah = n => fmt(n) + ' ₴';
  document.querySelectorAll('[data-gpu]').forEach(e => e.append(createGpuIcon({ id: e.dataset.gpu }, '')));

  let cash, coins, slots, wave, prices, won, clock = 0, dripAt = 0;
  function nextPrice(w) {
    const p = w.price, up = p < .75 ? .78 : p < 1.5 ? .72 : p < 2.5 ? .66 : p < 4 ? .6 : p < 5.25 ? .53 : p < 6.25 ? .43 : .3;
    let { dir, left } = w;
    if (p >= 7) { dir = -1; left = 1; } else if (p <= .25) { dir = 1; left = 1; }
    if (!dir || left <= 0) { dir = Math.random() < up ? 1 : -1; left = 4 + Math.floor(Math.random() * 7); }
    const price = Math.min(7, Math.max(.25, p * (1 + dir * (.025 + Math.random() * .02))));
    return { price, dir, left: price >= 7 || price <= .25 ? 0 : left - 1 };
  }
  const speed = () => slots.reduce((sum, c) => sum + (c ? c.rate : 0), 0) * SPEED;
  const say = text => { $('say').textContent = text; };

  function buy(card) {
    if (cash < card.price) return say(`${card.name} коштує ${fmt(card.price, 0)} ₴. Бракує ${uah(card.price - cash)}: ${coins * wave.price >= .01 ? 'продай намайнене' : 'почекай на монети'}.`);
    let at = slots.indexOf(null), back = 0, old = null;
    if (at < 0) { // ферма повна: слабша карта продається за пів ціни, як у грі
      at = slots.reduce((min, c, i) => c.rate < slots[min].rate ? i : min, 0); old = slots[at];
      if (old.rate >= card.rate) return say('Ферма повна. Замінити можна лише на потужнішу карту.');
      back = old.price / 2;
    }
    cash += back - card.price; slots[at] = card;
    drawSlot(at);
    $('shop').classList.remove('hint');
    say(old ? `${card.name} замість ${old.name}, за стару повернулося ${uah(back)}.` : `${card.name} майнить ${fmt(card.rate * SPEED, 0)} CRYP за секунду. Продавай, коли курс високий.`);
    draw();
  }
  function sell() {
    const sum = Math.round(coins * wave.price * 100) / 100;
    if (sum < .01) return say('Продавати ще нічого. Спершу постав карту.');
    say(`Продано ${fmt(coins)} CRYP за ${uah(sum)}.`);
    cash += sum; coins = 0;
    draw();
  }
  function drawSlot(i) {
    const box = $('slots').children[i], card = slots[i];
    box.className = card ? 'slot on' : 'slot'; box.replaceChildren(card ? createGpuIcon(card, '') : '+');
    box.setAttribute('aria-label', `Місце ${i + 1}: ` + (card ? card.name : 'порожнє'));
    if (card) { const drip = document.createElement('i'); drip.setAttribute('aria-hidden', 'true'); drip.textContent = '+' + fmt(card.rate * SPEED, 0); box.append(drip); }
  }
  function drawChart() {
    const low = Math.min(...prices) * .97, high = Math.max(...prices) * 1.03, y = p => 96 - (p - low) / (high - low) * 92;
    const line = prices.map((p, i) => `${(i / (POINTS - 1) * 300).toFixed(1)} ${y(p).toFixed(1)}`).join('L');
    $('chart').setAttribute('viewBox', '0 0 300 100');
    $('chart').innerHTML = `<path d="M0 100L${line}L300 100Z" fill="#56e6a0" opacity=".14"/><path d="M${line}" fill="none" stroke="#56e6a0" stroke-width="2.5" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>`;
    $('price').textContent = uah(wave.price);
    $('price').className = prices.at(-1) >= prices.at(-2) ? 'up' : 'down';
  }
  function draw() {
    $('cash').textContent = uah(cash); $('coins').textContent = fmt(coins) + ' CRYP';
    $('speed').textContent = `+${fmt(speed(), 0)} CRYP/с`; $('count').textContent = `Карт на фермі: ${slots.filter(Boolean).length}`;
    const sum = coins * wave.price;
    $('sell').textContent = sum >= .01 ? `Продати за ${uah(sum)}` : 'Продати CRYP'; $('sell').setAttribute('aria-disabled', sum < .01);
    CARDS.forEach((c, i) => $('shop').children[i].setAttribute('aria-disabled', cash < c.price));
    if (cash >= GOAL && !won) { won = true; $('won').hidden = false; }
    $('goalText').textContent = won ? 'Друге поле, Blue: грошей вистачає' : `До поля Blue: ${fmt(Math.floor(cash), 0)} з ${fmt(GOAL, 0)} ₴`;
    $('goal').style.transform = `scaleX(${won ? 1 : cash / GOAL})`;
  }
  function restart() {
    cash = START; coins = 0; won = false; slots = Array(SLOTS).fill(null); wave = { price: 2.6, dir: 0, left: 0 }; prices = [];
    while (prices.length < POINTS) { wave = nextPrice(wave); prices.push(wave.price); }
    slots.forEach((_, i) => drawSlot(i));
    $('won').hidden = true; $('shop').classList.add('hint'); say('Купи першу карту: GTX 1650 коштує 250 ₴.');
    drawChart(); draw();
  }

  $('slots').append(...Array.from({ length: SLOTS }, (_, i) => {
    const b = document.createElement('button'); b.type = 'button';
    b.onclick = () => { if (!slots[i]) { say('Обери карту в магазині: вона стане на вільне місце.'); $('shop').classList.add('hint'); } };
    return b;
  }));
  $('shop').append(...CARDS.map(card => {
    const b = document.createElement('button'), name = document.createElement('b'), rate = document.createElement('span'), price = document.createElement('em');
    b.type = 'button'; name.textContent = card.name; rate.textContent = fmt(card.rate * SPEED, 0) + ' CRYP/с'; price.textContent = fmt(card.price, 0) + ' ₴';
    b.append(createGpuIcon(card, ''), name, rate, price); b.onclick = () => buy(card);
    return b;
  }));
  $('sell').onclick = sell; $('again').onclick = restart;
  restart();

  let seen = false;
  new IntersectionObserver(list => { seen = list.at(-1).isIntersecting; $('farm').classList.toggle('still', !seen); }).observe($('farm'));
  setInterval(() => { // час іде лише тоді, коли ферму видно
    if (!seen || document.hidden) return;
    coins += speed() * .2; clock += .2; dripAt += .2;
    if (clock >= STEP) { clock = 0; wave = nextPrice(wave); prices.push(wave.price); prices.shift(); drawChart(); }
    if (dripAt >= 2) { dripAt = 0; document.querySelectorAll('.slot i').forEach(i => { i.classList.remove('go'); void i.offsetWidth; i.classList.add('go'); }); }
    draw();
  }, 200);
})();
