// 🔎 Slot Lab payout checker: a DevTools snippet
//
// What it does: watches every spin the game makes and compares the win with the published
// paytable (GET /api/paytable). Correct payouts are logged in green, wrong ones in red.
//
// How to use it (once):  DevTools → Sources → Snippets (in the left panel, maybe behind »)
//                        → + New snippet → paste this file → Ctrl+S
// Then on every page load: right-click the snippet → Run   (or Ctrl+Enter while it's open)
// Play normally, or run all outcomes automatically in the Console:  await payoutChecker.runAll()
//
// It only watches. It never changes what the game sends or receives.

(async () => {
  if (window.payoutChecker) return console.info("🔎 Payout checker is already running.");

  const paytable = await (await fetch("/api/paytable")).json();
  const results = [];

  // ------------------------------------------------------------ the rules, written from the SPEC (R5)
  // Written independently from the game's code on purpose: a checker that copies the code
  // would copy its bugs too.
  function expectedMultiplier(reels) {
    const [a, b, c] = reels;
    if (a === b && b === c) return paytable.threeOfAKind[a];
    if (reels.filter((s) => s === "CHERRY").length === 2) return paytable.twoCherries;
    return 0;
  }

  function check(bet, round) {
    const multiplier = expectedMultiplier(round.reels);
    const expected = Math.round(bet * multiplier * 100) / 100;
    const ok = Math.abs(round.win - expected) < 0.005;
    const line = `${round.roundId}  ${round.reels.join(" ")}  bet ${bet.toFixed(2)}`;
    results.push({ round: round.roundId, reels: round.reels.join(","), bet, paid: round.win, expected, ok });

    if (ok) console.log(`%c✔ ${line} → paid ${round.win} (×${multiplier})`, "color: #2e7d32");
    else console.error(`❌ PAYOUT MISMATCH  ${line} → paid ${round.win}, paytable says ${expected} (×${multiplier})`);
  }

  // ------------------------------------------------------------ listen to the game's network calls
  // The game calls fetch() for every request. We wrap fetch: the real request still happens,
  // we just read a copy of each successful /api/spin answer.
  const realFetch = window.fetch;
  window.fetch = async (input, options = {}) => {
    const response = await realFetch(input, options);
    const url = typeof input === "string" ? input : input.url;
    if (url.includes("/api/spin") && response.ok) {
      const bet = JSON.parse(options.body).bet;
      response.clone().json().then((round) => check(bet, round));
    }
    return response;
  };

  // ------------------------------------------------------------ optional: drive the game by itself
  // Uses the game's QA hook (window.slotLab) to force each outcome, then clicks SPIN like a player.
  async function runAll() {
    const outcomes = ["CHERRY,CHERRY,CHERRY", "LEMON,LEMON,LEMON", "BELL,BELL,BELL", "STAR,STAR,STAR",
                      "SEVEN,SEVEN,SEVEN", "CHERRY,CHERRY,LEMON", "LEMON,BELL,STAR"];
    const button = document.querySelector('[data-testid="spin-button"]');
    for (const outcome of outcomes) {
      slotLab.forceNext(outcome);
      button.click();
      await new Promise((resolve) => {             // wait until the button says SPIN again
        const timer = setInterval(() => button.textContent === "SPIN" && (clearInterval(timer), resolve()), 100);
        setTimeout(() => (clearInterval(timer), resolve()), 5000);   // give up if the game froze
      });
    }
    slotLab.forceNext("");
    summary();
  }

  function summary() {
    console.table(results);
    const failed = results.filter((r) => !r.ok).length;
    console[failed ? "error" : "info"](`🔎 ${results.length} spins checked, ${failed} wrong.`);
  }

  window.payoutChecker = { runAll, summary, results, paytable };
  console.info("🔎 Payout checker is ON. Play normally, or run:  await payoutChecker.runAll()");

  // 📝 Ideas to extend it yourself:
  //  - also check the balance: new balance = old balance − bet + win (R4), with max 2 decimals
  //  - flag a spin that took longer than 2 seconds (performance)
})();
