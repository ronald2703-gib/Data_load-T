(() => {
  "use strict";

  const body = document.body;
  const CALC_URL = body.dataset.calcUrl;
  const STATUS_URL = body.dataset.statusUrl;
  const MAX_M2 = 100000;

  const $ = (id) => document.getElementById(id);
  const els = {
    form: $("form"), m2: $("m2"), submit: $("submit"), error: $("error"),
    result: $("result"), price: $("price"), perM2: $("pricePerM2"),
    note: $("note"), status: $("status"), formula: $("formula"),
  };
  const chips = [...document.querySelectorAll(".chip")];

  const grouped = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 0 });
  const pesos = (n) => `${n < 0 ? "-" : ""}$ ${grouped.format(Math.abs(Math.round(n)))}`;

  let controller = null;
  let debounceId = null;
  let animId = null;
  let shown = parseFloat(els.price.dataset.value || "0") || 0;

  function setStatus(state, text) {
    els.status.dataset.state = state;
    els.status.querySelector(".status__text").textContent = text;
  }
  function showError(msg) { els.error.textContent = msg; els.error.hidden = !msg; }
  function syncChips(v) { chips.forEach((c) => c.classList.toggle("is-active", +c.dataset.m2 === v)); }

  // Misma regla que el servidor: con coma, la coma es decimal y los puntos son miles.
  function readValue() {
    let raw = els.m2.value.trim().replace(/\s/g, "");
    if (!raw) return { empty: true };
    if (raw.includes(",")) raw = raw.replace(/\./g, "").replace(",", ".");
    const value = Number(raw);
    if (!Number.isFinite(value) || value <= 0) return { error: "Ingresa una superficie mayor que 0." };
    if (value > MAX_M2) return { error: `La superficie máxima es ${grouped.format(MAX_M2)} m².` };
    return { value };
  }

  function animatePrice(to) {
    cancelAnimationFrame(animId);
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
      els.price.textContent = pesos(to); shown = to; return;
    }
    const from = shown, start = performance.now(), dur = 550;
    const tick = (now) => {
      const t = Math.min(1, (now - start) / dur);
      shown = from + (to - from) * (1 - Math.pow(1 - t, 3));
      els.price.textContent = pesos(shown);
      if (t < 1) animId = requestAnimationFrame(tick);
    };
    animId = requestAnimationFrame(tick);
  }

  async function getJson(url, signal) {
    const res = await fetch(url, { headers: { Accept: "application/json" }, signal });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Error ${res.status}`);
    return data;
  }

  async function checkApi() {
    try {
      const info = await getJson(STATUS_URL);
      setStatus("ok", "API conectada");
      if (typeof info.pendiente_m === "number") {
        els.formula.textContent = `Regresión lineal · ${pesos(info.pendiente_m)} por cada m² adicional`;
      }
    } catch { setStatus("error", "API sin conexión"); }
  }

  async function predict() {
    const { value, error, empty } = readValue();
    if (empty) { showError(""); els.result.hidden = true; return; }
    if (error) { showError(error); return; }
    showError("");

    controller?.abort();
    controller = new AbortController();
    els.submit.disabled = true;

    try {
      const data = await getJson(`${CALC_URL}?m2=${encodeURIComponent(value)}`, controller.signal);
      setStatus("ok", "API conectada");
      render(data);
    } catch (err) {
      if (err.name === "AbortError") return;
      setStatus("error", "API sin conexión");
      showError(err instanceof TypeError ? "No se pudo conectar con el servidor." : err.message);
    } finally { els.submit.disabled = false; }
  }

  function render(d) {
    els.result.hidden = false;
    els.result.classList.toggle("is-negative", d.negativo);
    animatePrice(d.precio_estimado_cop);
    els.perM2.textContent = d.por_m2_formato;
    els.note.textContent = d.nota;
    els.note.hidden = !d.nota;
  }

  // Con JavaScript activo se calcula sin recargar la página
  els.form.addEventListener("submit", (e) => { e.preventDefault(); predict(); });

  els.m2.addEventListener("input", () => {
    const { value } = readValue();
    syncChips(value ?? -1);
    clearTimeout(debounceId);
    debounceId = setTimeout(predict, 300);
  });

  chips.forEach((chip) => chip.addEventListener("click", () => {
    els.m2.value = chip.dataset.m2;
    syncChips(+chip.dataset.m2);
    predict();
  }));

  syncChips(readValue().value ?? -1);
  checkApi();
  if (els.m2.value.trim() && els.result.hidden) predict();
})();
