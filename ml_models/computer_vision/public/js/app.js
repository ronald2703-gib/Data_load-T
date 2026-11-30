(() => {
  "use strict";

  /* ---------- Configuración ---------- */
  const MAX_SIDE = 1280;        // las fotos se reducen antes de enviarlas (Vercel admite 4,5 MB por petición)
  const LIVE_WIDTH = 480;       // ancho de cada fotograma que se analiza en vivo
  const LIVE_INTERVAL = 90;     // ms mínimos entre análisis
  const MINT = "#4ee0c1";

  const $ = (id) => document.getElementById(id);
  const els = {
    pill: $("pill"), pillText: $("pillText"),
    stage: $("stage"), tabs: [...document.querySelectorAll(".modes__tab")],
    panelImage: $("panel-image"), panelLive: $("panel-live"),
    drop: $("drop"), photo: $("photo"), file: $("file"),
    liveIdle: $("liveIdle"), liveBox: $("liveBox"), video: $("video"), overlay: $("overlay"),
    actionsImage: $("actions-image"), actionsLive: $("actions-live"),
    pick: $("pick"), sample: $("sample"), download: $("download"), camToggle: $("camToggle"),
    msg: $("msg"), count: $("count"), meta: $("meta"), faces: $("faces"),
    strict: $("strict"), strictOut: $("strictOut"),
  };

  const state = {
    mode: "image",
    minNeighbors: 5,
    source: null,          // canvas con la imagen reducida (modo imagen)
    blob: null,            // JPEG que se envía a la API
    imageController: null,
    live: false, liveRun: 0, stream: null,
    shown: { image: null, live: null },   // último resultado de cada modo
  };

  /* ---------- Utilidades ---------- */
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const canvasToBlob = (canvas, type, quality) =>
    new Promise((resolve, reject) =>
      canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("No se pudo procesar la imagen."))), type, quality));

  function showMsg(text) { els.msg.textContent = text; els.msg.hidden = !text; }
  function setBusy(on) { els.stage.classList.toggle("is-busy", on); }

  let countAnim = 0;
  function animateCount(to) {
    cancelAnimationFrame(countAnim);
    const from = parseInt(els.count.textContent, 10) || 0;
    if (from === to || matchMedia("(prefers-reduced-motion: reduce)").matches) { els.count.textContent = to; return; }
    const start = performance.now(), dur = 450;
    const tick = (now) => {
      const t = Math.min(1, (now - start) / dur);
      els.count.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - t, 3)));
      if (t < 1) countAnim = requestAnimationFrame(tick);
    };
    countAnim = requestAnimationFrame(tick);
  }

  /* ---------- API ---------- */
  async function detect(blob, signal) {
    let res;
    try {
      res = await fetch(`/api/detect?min_neighbors=${state.minNeighbors}`, {
        method: "POST",
        headers: { "Content-Type": "application/octet-stream" },
        body: blob,
        signal,
      });
    } catch (err) {
      if (err.name === "AbortError") throw err;
      throw new Error("No se pudo conectar con el servidor. Revisa tu conexión e inténtalo de nuevo.");
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      if (typeof data.detail === "string") throw new Error(data.detail);
      throw new Error(res.status === 413 ? "La imagen es demasiado grande." : `El servidor respondió con el error ${res.status}.`);
    }
    return data;
  }

  async function checkHealth() {
    try {
      const res = await fetch("/api/health");
      const data = await res.json();
      if (!res.ok || data.status !== "ok") throw new Error();
      els.pill.dataset.state = "ok"; els.pillText.textContent = "Servidor listo";
    } catch {
      els.pill.dataset.state = "error"; els.pillText.textContent = "Servidor sin conexión";
    }
  }

  /* ---------- Dibujo de rostros ---------- */
  function roundedRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    if (ctx.roundRect) ctx.roundRect(x, y, w, h, r); else ctx.rect(x, y, w, h);
  }

  function drawFaces(ctx, faces, { lw, mirrorW = 0 }) {
    ctx.save();
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    faces.forEach((f, i) => {
      const x = mirrorW ? mirrorW - f.x - f.w : f.x;
      const { y, w, h } = f;
      const c = Math.max(8, Math.min(w, h) * 0.24);

      ctx.shadowColor = "rgba(0,0,0,.6)"; ctx.shadowBlur = lw * 2;
      ctx.strokeStyle = MINT; ctx.lineWidth = lw;

      ctx.globalAlpha = 0.4;                       // marco tenue
      roundedRect(ctx, x, y, w, h, lw * 2); ctx.stroke();

      ctx.globalAlpha = 1;                         // esquinas fuertes
      ctx.beginPath();
      ctx.moveTo(x, y + c); ctx.lineTo(x, y); ctx.lineTo(x + c, y);
      ctx.moveTo(x + w - c, y); ctx.lineTo(x + w, y); ctx.lineTo(x + w, y + c);
      ctx.moveTo(x + w, y + h - c); ctx.lineTo(x + w, y + h); ctx.lineTo(x + w - c, y + h);
      ctx.moveTo(x + c, y + h); ctx.lineTo(x, y + h); ctx.lineTo(x, y + h - c);
      ctx.lineWidth = lw * 1.6; ctx.stroke();

      // Etiqueta con el número
      ctx.shadowColor = "transparent";
      const fs = Math.max(11, lw * 5), pad = fs * 0.45, label = String(i + 1);
      ctx.font = `700 ${fs}px system-ui, sans-serif`;
      const tw = ctx.measureText(label).width + pad * 2, th = fs + pad;
      const ty = y - th >= 0 ? y - th : y;
      ctx.fillStyle = MINT; roundedRect(ctx, x, ty, tw, th, lw); ctx.fill();
      ctx.fillStyle = "#05261f"; ctx.textBaseline = "middle";
      ctx.fillText(label, x + pad, ty + th / 2 + 1);
    });
    ctx.restore();
  }

  /* ---------- Panel de lectura ---------- */
  function renderReadout() {
    const r = state.shown[state.mode];
    els.faces.replaceChildren();
    if (!r) {
      animateCount(0);
      els.meta.textContent = state.mode === "image" ? "Sube una imagen para empezar." : "Inicia la cámara para empezar.";
      return;
    }
    animateCount(r.count);
    els.meta.textContent = r.meta;
    if (state.mode === "image") {
      r.faces.slice(0, 40).forEach((f, i) => {
        const li = document.createElement("li");
        const a = document.createElement("span"), b = document.createElement("span");
        a.textContent = `Rostro ${i + 1}`; b.textContent = `${f.w} × ${f.h} px`;
        li.append(a, b); els.faces.append(li);
      });
    }
  }

  /* ---------- Modo imagen ---------- */
  async function loadBitmap(file) {
    try { return await createImageBitmap(file); }
    catch {
      const url = URL.createObjectURL(file);
      try {
        const img = new Image(); img.src = url; await img.decode(); return img;
      } finally { URL.revokeObjectURL(url); }
    }
  }

  async function handleFile(file) {
    if (!file) return;
    if (!file.type.startsWith("image/")) { showMsg("Elige un archivo de imagen (JPG, PNG o WEBP)."); return; }
    showMsg("");
    try {
      const bmp = await loadBitmap(file);
      const bw = bmp.width, bh = bmp.height;
      const scale = Math.min(1, MAX_SIDE / Math.max(bw, bh));
      const src = document.createElement("canvas");
      src.width = Math.round(bw * scale); src.height = Math.round(bh * scale);
      src.getContext("2d").drawImage(bmp, 0, 0, src.width, src.height);
      if (bmp.close) bmp.close();

      state.source = src;
      state.blob = await canvasToBlob(src, "image/jpeg", 0.88);

      els.photo.width = src.width; els.photo.height = src.height;
      els.photo.getContext("2d").drawImage(src, 0, 0);
      els.drop.hidden = true; els.photo.hidden = false;
      await runImageDetection();
    } catch (err) {
      showMsg(err.name === "EncodingError" || /decode/i.test(err.message || "")
        ? "No se pudo leer esa imagen. Prueba con un JPG, PNG o WEBP."
        : err.message || "No se pudo leer esa imagen.");
    }
  }

  async function runImageDetection() {
    if (!state.blob) return;
    state.imageController?.abort();
    const controller = (state.imageController = new AbortController());
    setBusy(true); showMsg("");
    try {
      const data = await detect(state.blob, controller.signal);
      const { source, } = state;
      const ctx = els.photo.getContext("2d");
      ctx.clearRect(0, 0, els.photo.width, els.photo.height);
      ctx.drawImage(source, 0, 0);
      drawFaces(ctx, data.faces, { lw: Math.max(2, source.width / 380) });

      state.shown.image = { count: data.count, faces: data.faces, meta: `Analizada en ${Math.round(data.ms)} ms · ${data.width} × ${data.height} px` };
      els.download.disabled = false;
      if (state.mode === "image") renderReadout();
    } catch (err) {
      if (err.name === "AbortError") return;
      showMsg(err.message);
    } finally {
      if (state.imageController === controller) setBusy(false);
    }
  }

  async function loadSample() {
    try {
      const res = await fetch("/img/ejemplo.jpg");
      if (!res.ok) throw new Error();
      const blob = await res.blob();
      await handleFile(new File([blob], "ejemplo.jpg", { type: "image/jpeg" }));
    } catch { showMsg("No se pudo cargar la foto de ejemplo."); }
  }

  async function downloadResult() {
    const blob = await canvasToBlob(els.photo, "image/png");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "rostros-detectados.png";
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  /* ---------- Modo cámara ---------- */
  function cameraErrorMessage(err) {
    switch (err.name) {
      case "NotAllowedError": case "SecurityError":
        return "No hay permiso para usar la cámara. Habilítalo en el candado de la barra de direcciones y vuelve a intentarlo.";
      case "NotFoundError": case "OverconstrainedError":
        return "No se encontró ninguna cámara en este dispositivo.";
      case "NotReadableError":
        return "La cámara está siendo usada por otra aplicación. Ciérrala e inténtalo de nuevo.";
      default: return "No se pudo iniciar la cámara.";
    }
  }

  async function startCamera() {
    showMsg("");
    if (!navigator.mediaDevices?.getUserMedia) {
      showMsg("Este navegador no permite usar la cámara en esta página. Abre el sitio con HTTPS.");
      return;
    }
    els.camToggle.disabled = true;
    try {
      state.stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } }, audio: false,
      });
      els.video.srcObject = state.stream;
      await els.video.play();
    } catch (err) {
      showMsg(cameraErrorMessage(err));
      stopCamera();
      els.camToggle.disabled = false;
      return;
    }
    els.liveIdle.hidden = true; els.liveBox.hidden = false;
    els.camToggle.textContent = "Detener cámara";
    els.camToggle.classList.remove("btn--primary"); els.camToggle.classList.add("btn--stop");
    els.camToggle.disabled = false;
    state.live = true;
    liveLoop(++state.liveRun);
  }

  function stopCamera() {
    state.live = false; state.liveRun++;
    state.stream?.getTracks().forEach((t) => t.stop());
    state.stream = null; els.video.srcObject = null;
    els.overlay.getContext("2d").clearRect(0, 0, els.overlay.width, els.overlay.height);
    els.liveBox.hidden = true; els.liveIdle.hidden = false;
    els.camToggle.textContent = "Iniciar cámara";
    els.camToggle.classList.add("btn--primary"); els.camToggle.classList.remove("btn--stop");
    setBusy(false);
  }

  async function liveLoop(run) {
    const cap = document.createElement("canvas");
    const cctx = cap.getContext("2d");
    const octx = els.overlay.getContext("2d");
    let fps = 0;

    while (state.live && run === state.liveRun) {
      const t0 = performance.now();
      if (els.video.readyState >= 2 && !document.hidden && els.video.videoWidth) {
        const w = Math.min(LIVE_WIDTH, els.video.videoWidth);
        const h = Math.round((els.video.videoHeight * w) / els.video.videoWidth);
        cap.width = w; cap.height = h;
        cctx.drawImage(els.video, 0, 0, w, h);
        try {
          const blob = await canvasToBlob(cap, "image/jpeg", 0.7);
          const data = await detect(blob);
          if (!state.live || run !== state.liveRun) break;

          els.overlay.width = w; els.overlay.height = h;   // al cambiar el tamaño se limpia el lienzo
          drawFaces(octx, data.faces, { lw: 2, mirrorW: w });

          const dt = performance.now() - t0;
          fps = fps ? fps * 0.7 + (1000 / dt) * 0.3 : 1000 / dt;
          state.shown.live = { count: data.count, faces: data.faces, meta: `${fps.toFixed(1)} análisis por segundo` };
          if (state.mode === "live") renderReadout();
          showMsg("");
        } catch (err) {
          if (!state.live || run !== state.liveRun) break;
          showMsg(err.message);
          await sleep(1500);
        }
      }
      await sleep(Math.max(30, LIVE_INTERVAL - (performance.now() - t0)));
    }
  }

  /* ---------- Cambio de modo ---------- */
  function setMode(mode) {
    if (mode === state.mode) return;
    if (state.mode === "live") stopCamera();
    state.mode = mode;
    els.tabs.forEach((t) => {
      const on = t.dataset.mode === mode;
      t.setAttribute("aria-selected", String(on)); t.tabIndex = on ? 0 : -1;
    });
    els.panelImage.hidden = mode !== "image"; els.panelLive.hidden = mode !== "live";
    els.actionsImage.hidden = mode !== "image"; els.actionsLive.hidden = mode !== "live";
    showMsg(""); renderReadout();
  }

  /* ---------- Eventos ---------- */
  els.tabs.forEach((tab) => {
    tab.addEventListener("click", () => setMode(tab.dataset.mode));
    tab.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      const next = els.tabs.find((t) => t !== tab);
      setMode(next.dataset.mode); next.focus();
    });
  });

  els.drop.addEventListener("click", () => els.file.click());
  els.pick.addEventListener("click", () => els.file.click());
  els.sample.addEventListener("click", loadSample);
  els.download.addEventListener("click", downloadResult);
  els.camToggle.addEventListener("click", () => (state.live ? stopCamera() : startCamera()));
  els.file.addEventListener("change", () => { handleFile(els.file.files[0]); els.file.value = ""; });

  // Arrastrar y soltar sobre el visor
  ["dragenter", "dragover"].forEach((ev) =>
    els.stage.addEventListener(ev, (e) => { if (state.mode !== "image") return; e.preventDefault(); els.drop.classList.add("is-over"); }));
  ["dragleave", "drop"].forEach((ev) =>
    els.stage.addEventListener(ev, () => els.drop.classList.remove("is-over")));
  els.stage.addEventListener("drop", (e) => {
    if (state.mode !== "image") return;
    e.preventDefault(); handleFile(e.dataTransfer.files[0]);
  });

  // Pegar una imagen del portapapeles
  document.addEventListener("paste", (e) => {
    if (state.mode !== "image") return;
    const file = [...(e.clipboardData?.files || [])].find((f) => f.type.startsWith("image/"));
    if (file) handleFile(file);
  });

  // Control de exigencia (minNeighbors)
  let strictTimer = 0;
  els.strict.addEventListener("input", () => {
    state.minNeighbors = Number(els.strict.value);
    els.strictOut.textContent = els.strict.value;
    clearTimeout(strictTimer);
    if (state.mode === "image" && state.blob) strictTimer = setTimeout(runImageDetection, 350);
  });

  window.addEventListener("pagehide", stopCamera);

  checkHealth();
  renderReadout();
})();
