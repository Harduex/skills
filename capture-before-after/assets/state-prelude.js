// Helpers for one web state script. Paste this at the top of every state file, then reach the
// state and return what the capture needs to prove. Run the file through your browser tool's
// "evaluate a script from a file" action, then take the screenshot.
//
//   async () => {
//     /* this prelude */
//     try {
//       await ready('main'); noMotion(); await settle(800);
//       await clickText('button', 'Share');
//       await waitFor(() => byText('h2', 'Share project'));   // content both sides render
//       return { id: 'S07', ok: true, version: VERSION(), url: location.pathname + location.search };
//     } catch (e) {
//       return { id: 'S07', ok: false, err: String(e && e.message || e).slice(0, 300) };
//     }
//   }
//
// VERSION() must read something only the build under test serves (a build id, a design token,
// a meta tag). Fill it in per project, and check its value on every result.
const VERSION = () => document.documentElement.dataset.build || document.querySelector('meta[name=build]')?.content || 'unknown';
const sleep = ms => new Promise(r => setTimeout(r, ms));
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const shown = e => !!e && e.getClientRects().length > 0;
const txt = e => (e.textContent || '').replace(/\s+/g, ' ').trim();
const waitFor = async (what, timeout = 20000) => {
  const end = Date.now() + timeout;
  while (Date.now() < end) {
    const v = typeof what === 'string' ? $$(what).find(shown) : what();
    if (v) return v;
    await sleep(150);
  }
  throw new Error('timeout waiting for ' + String(what).slice(0, 120));
};
const byText = (sel, m) => $$(sel).find(e => shown(e) && (m instanceof RegExp ? m.test(txt(e)) : txt(e) === m));
const click = async (sel, pause = 500) => { const e = await waitFor(sel); e.click(); await sleep(pause); return e; };
const clickText = async (sel, m, pause = 500) => { const e = await waitFor(() => byText(sel, m)); e.click(); await sleep(pause); return e; };
const esc = async () => {
  const t = document.activeElement || document.body;
  for (const type of ['keydown', 'keyup']) t.dispatchEvent(new KeyboardEvent(type, { key: 'Escape', code: 'Escape', keyCode: 27, bubbles: true }));
  await sleep(500);
};
// Freeze motion so both sides are shot in the same frame: no transitions, animations or caret.
const noMotion = () => {
  if ($('#__cap_style')) return;
  const s = document.createElement('style');
  s.id = '__cap_style';
  s.textContent = '*,*::before,*::after{transition:none!important;animation-duration:0s!important;animation-delay:0s!important;caret-color:transparent!important}';
  document.head.appendChild(s);
};
const settle = async (ms = 600) => { await sleep(ms); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); };
const ready = async (sel = 'main, #root > *, #app > *, body > *') => { await waitFor(sel, 30000); };
// React only: the props of a DOM node, to call a handler that a synthetic click does not reach.
const reactProps = e => { const k = Object.keys(e).find(k => k.startsWith('__reactProps')); return k ? e[k] : {}; };
