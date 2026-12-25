// Slot Lab game page. Talks to the API with fetch(): watch it in DevTools > Network.
"use strict";

const SYMBOLS = ["CHERRY", "LEMON", "BELL", "STAR", "SEVEN"];
const EMOJI = { CHERRY: "🍒", LEMON: "🍋", BELL: "🔔", STAR: "⭐", SEVEN: "7️⃣" };

const $ = (testId) => document.querySelector(`[data-testid="${testId}"]`);
const canvas = $("reels");
const ctx = canvas.getContext("2d");
const debugMode = new URLSearchParams(location.search).get("debug") === "1";

const state = {
  token: localStorage.getItem("slotlab.token"),
  bet: 1.0,
  balance: null,
  lastWin: 0,
  reels: ["SEVEN", "SEVEN", "SEVEN"],
  spinning: false,
  forcedOutcome: "",
};

let settings = { minBet: 0.1, maxBet: 10, betStep: 0.1, seededBugs: false, assets: {} };
const symbolImages = {};

// ---------------------------------------------------------------- settings & assets
async function loadSettings() {
  settings = await (await fetch("/api/config")).json();
  $("version").textContent = "v" + settings.version;

  if (settings.seededBugs) settings.maxBet = 20.0; // seeded bug B6

  if (settings.assets.logo) {
    $("logo").src = "/static/img/logo.png";
    $("logo").hidden = false;
  }
  if (settings.assets.background) document.body.classList.add("has-background");
  if (settings.assets.favicon) document.querySelector("link[rel=icon]").href = "/static/img/favicon.png";
  if (settings.assets.symbols) await loadSymbolImages();
}

function loadSymbolImages() {
  return Promise.all(SYMBOLS.map((symbol) => new Promise((resolve) => {
    const img = new Image();
    img.onload = () => { symbolImages[symbol] = img; resolve(); };
    img.onerror = resolve; // fall back to the emoji
    img.src = `/static/img/symbols/${symbol.toLowerCase()}.png`;
  })));
}

function restoreBet() {
  const saved = localStorage.getItem("slotlab.bet");
  if (saved === null) return;
  if (settings.seededBugs) {
    state.bet = parseFloat(saved); // seeded bug B7: the saved value is never checked
    return;
  }
  const value = Number(saved);
  if (isValidBet(value)) state.bet = value; // anything else keeps the default bet
}

// R2: between min and max, in whole steps. NaN fails every comparison, so text is rejected too.
function isValidBet(value) {
  const steps = value / settings.betStep;
  return value >= settings.minBet && value <= settings.maxBet && Math.abs(steps - Math.round(steps)) < 1e-6;
}

// ---------------------------------------------------------------- drawing (canvas)
function drawSymbol(symbol, x, y, size) {
  const img = symbolImages[symbol];
  if (img) {
    ctx.drawImage(img, x - size / 2, y - size / 2, size, size);
  } else {
    ctx.font = `${size * 0.8}px serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(EMOJI[symbol] ?? "?", x, y + 6);
  }
}

function drawReels(symbols, blurred = false) {
  const reelWidth = canvas.width / 3;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  symbols.forEach((symbol, i) => {
    ctx.fillStyle = i % 2 ? "#fff1cc" : "#fff8e7";
    ctx.fillRect(i * reelWidth, 0, reelWidth, canvas.height);
    ctx.globalAlpha = blurred ? 0.35 : 1;
    drawSymbol(symbol, i * reelWidth + reelWidth / 2, canvas.height / 2, 120);
    ctx.globalAlpha = 1;
  });
  ctx.strokeStyle = "#e8b020"; // payline
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(8, canvas.height / 2);
  ctx.lineTo(canvas.width - 8, canvas.height / 2);
  ctx.stroke();
}

function animateSpin(durationMs = 700) {
  const started = performance.now();
  const randomSymbol = () => SYMBOLS[Math.floor(Math.random() * SYMBOLS.length)];
  return new Promise((resolve) => {
    function frame(now) {
      drawReels([randomSymbol(), randomSymbol(), randomSymbol()], true);
      if (now - started < durationMs) requestAnimationFrame(frame);
      else resolve();
    }
    requestAnimationFrame(frame);
  });
}

// ---------------------------------------------------------------- UI
function render() {
  $("balance").textContent = state.balance === null ? "—" : state.balance.toFixed(2);
  $("last-win").textContent = state.lastWin.toFixed(2);
  $("bet").textContent = state.bet.toFixed(2);
  $("spin-button").disabled = state.spinning;
  $("spin-button").textContent = state.spinning ? "..." : "SPIN";
  renderPaytableWins();
}

// ---------------------------------------------------------------- paytable (shown to the player)
let paytable = null;

function symbolIcon(symbol) {
  const img = symbolImages[symbol];
  return img ? `<img src="${img.src}" alt="${symbol}">` : `<span role="img" aria-label="${symbol}">${EMOJI[symbol]}</span>`;
}

async function loadPaytable() {
  paytable = await (await fetch("/api/paytable")).json();
  const rows = [...SYMBOLS].reverse().map((s) => ({ icons: symbolIcon(s).repeat(3), multiplier: paytable.threeOfAKind[s] }));
  rows.push({ icons: symbolIcon("CHERRY").repeat(2), multiplier: paytable.twoCherries, note: "any 2" });
  $("paytable").innerHTML = rows.map((row) => `
    <li data-multiplier="${row.multiplier}">
      <span class="icons">${row.icons}</span>
      <span class="multiplier">×${row.multiplier}${row.note ? ` <small>${row.note}</small>` : ""}</span>
      <span class="pays"></span>
    </li>`).join("");
  renderPaytableWins();
}

function renderPaytableWins() {
  if (!paytable) return;
  for (const li of $("paytable").children) {
    li.querySelector(".pays").textContent = (state.bet * li.dataset.multiplier).toFixed(2);
  }
}

function say(text) {
  $("message").textContent = text;
}

function setBet(value) {
  const clamped = Math.min(settings.maxBet, Math.max(settings.minBet, value));
  state.bet = Math.round(clamped * 100) / 100;
  localStorage.setItem("slotlab.bet", state.bet.toFixed(2));
  render();
}

// ---------------------------------------------------------------- API
async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(path, { ...options, headers });
  return { status: response.status, data: await response.json() };
}

async function startSession() {
  const playerId = "guest-" + Math.floor(Math.random() * 10000);
  const { data } = await api("/api/session", { method: "POST", body: JSON.stringify({ playerId }) });
  state.token = data.token;
  state.balance = data.balance;
  localStorage.setItem("slotlab.token", data.token);
}

async function loadBalance() {
  if (!state.token) return startSession();
  const { status, data } = await api("/api/balance");
  if (status === 401) {
    console.warn("Session invalid or expired, starting a new one");
    return startSession();
  }
  state.balance = data.balance;
}

async function loadHistory() {
  const { status, data } = await api("/api/history?limit=10");
  if (status !== 200) return;
  $("history-list").innerHTML = data.rounds
    .map((r) => `<li>${r.roundId}: ${r.reels.map((s) => EMOJI[s]).join(" ")} · bet ${r.bet.toFixed(2)} → win ${r.win.toFixed(2)}</li>`)
    .join("");
}

async function spin() {
  if (state.spinning) return;
  state.spinning = true;
  say("");
  render();

  const headers = state.forcedOutcome ? { "X-Debug-Outcome": state.forcedOutcome } : {};
  const [{ status, data }] = await Promise.all([
    api("/api/spin", {
      method: "POST",
      headers,
      body: JSON.stringify({ bet: state.bet, requestId: crypto.randomUUID() }),
    }),
    animateSpin(),
  ]);

  if (status !== 200 && !settings.seededBugs) { // seeded bug B6: no error handling
    drawReels(state.reels);
    say(`⚠️ ${typeof data.detail === "string" ? data.detail : "Spin rejected"}`);
    state.spinning = false;
    render();
    return;
  }

  state.reels = data.reels;
  state.lastWin = data.win;
  state.balance = data.balance;
  drawReels(state.reels);
  if (data.win > 0) say(`🎉 You won ${data.win.toFixed(2)} EUR!`);

  state.spinning = false;
  render();
  loadHistory();
}

// ---------------------------------------------------------------- wiring
// Press = one step. Hold = keeps stepping, faster after a while. Keyboard (Enter/Space on the button) = one step.
function holdToRepeat(button, step) {
  let timer = null;
  const stop = () => { clearTimeout(timer); timer = null; };
  const repeat = (delay, count) => {
    timer = setTimeout(() => { step(); repeat(count >= 5 ? 30 : 100, count + 1); }, delay);
  };
  button.addEventListener("pointerdown", (event) => {
    if (event.button !== 0) return;
    step();
    repeat(400, 0);
  });
  ["pointerup", "pointerleave", "pointercancel"].forEach((name) => button.addEventListener(name, stop));
  window.addEventListener("blur", stop);
  button.addEventListener("contextmenu", (event) => event.preventDefault()); // no menu on a phone long-press
  button.addEventListener("click", (event) => { if (event.detail === 0) step(); }); // detail 0 = keyboard
}

function wireControls() {
  holdToRepeat($("bet-minus"), () => setBet(state.bet - settings.betStep));
  holdToRepeat($("bet-plus"), () => setBet(state.bet + settings.betStep));
  $("spin-button").addEventListener("click", spin);
  document.addEventListener("keydown", (event) => {
    if (event.code === "Space") {
      event.preventDefault();
      spin();
    }
  });
  if (debugMode) {
    $("debug-panel").hidden = false;
    $("force-outcome").addEventListener("change", (e) => { state.forcedOutcome = e.target.value; });
  }
}

// Test hook for automation: canvas content is invisible to DOM locators.
window.slotLab = {
  get state() { return { ...state, token: undefined }; },
  forceNext(outcome) { state.forcedOutcome = outcome; },
};

(async function init() {
  await loadSettings();
  restoreBet();
  wireControls();
  drawReels(state.reels);
  await loadPaytable();
  await loadBalance();
  render();
  loadHistory();
})();
