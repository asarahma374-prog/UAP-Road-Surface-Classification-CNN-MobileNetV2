"use strict";

const $ = selector => document.querySelector(selector);
const file = $("#file");
const preview = $("#preview");
const run = $("#run");
const runLabel = $(".run-label");
const status = $("#status");
const results = $("#results");
const placeholder = $("#placeholder");
const drop = $("#drop");
const clear = $("#clear");
const filename = $("#filename");
const resultState = $("#result-state");
const exampleButtons = [...document.querySelectorAll("[data-example]")];
const names = { dry: "Kering", wet: "Basah", fresh_snow: "Salju baru" };
const order = ["dry", "wet", "fresh_snow"];

let selected = null;
let previewUrl = null;
let busy = false;
let generation = 0;

function state(text, mode = "") {
  resultState.textContent = text;
  resultState.className = mode;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function idle(title = "Belum ada hasil analisis.", hint = "Pilih foto untuk mulai.") {
  results.className = "empty";
  results.replaceChildren(el("p", "", title), el("small", "", hint));
}

function invalidate() {
  if (previewUrl) URL.revokeObjectURL(previewUrl);
  previewUrl = null;
  selected = null;
  file.value = "";
  preview.removeAttribute("src");
  preview.classList.remove("preview-enter");
  preview.hidden = true;
  placeholder.hidden = false;
  filename.textContent = "Belum ada foto";
  run.disabled = true;
  for (const button of exampleButtons) button.setAttribute("aria-pressed", "false");
}

function resetSelection() {
  invalidate();
  state("Menunggu foto");
  status.textContent = "";
  idle();
}

async function choose(imageFile, exampleKey) {
  if (!imageFile || busy) return;
  const seq = ++generation;
  resetSelection();

  if (imageFile.size > 12 * 1024 * 1024) {
    status.textContent = "Ukuran foto terlalu besar (maks. 12 MB).";
    return;
  }
  if (imageFile.type && !["image/jpeg", "image/png", "image/webp"].includes(imageFile.type)) {
    status.textContent = "Gunakan file JPG, PNG, atau WEBP.";
    return;
  }

  const objectUrl = URL.createObjectURL(imageFile);
  const probe = new Image();
  probe.src = objectUrl;
  try {
    await probe.decode();
  } catch {
    URL.revokeObjectURL(objectUrl);
    if (seq === generation) status.textContent = "File tidak dapat dibaca sebagai gambar.";
    return;
  }
  if (seq !== generation) {
    URL.revokeObjectURL(objectUrl);
    return;
  }
  if (Math.min(probe.naturalWidth, probe.naturalHeight) < 32) {
    URL.revokeObjectURL(objectUrl);
    status.textContent = "Foto terlalu kecil (minimal 32 × 32 piksel).";
    return;
  }

  selected = imageFile;
  previewUrl = objectUrl;
  preview.src = objectUrl;
  preview.hidden = false;
  preview.classList.add("preview-enter");
  placeholder.hidden = true;
  filename.textContent = exampleKey ? "Contoh · " + names[exampleKey] : imageFile.name;
  for (const button of exampleButtons) {
    button.setAttribute("aria-pressed", String(button.dataset.example === exampleKey));
  }
  run.disabled = false;
  state("Foto siap");
  idle("Foto siap dianalisis.", "Klik Analisis kedua model untuk melihat hasil.");
}

file.addEventListener("change", () => choose(file.files[0]));
drop.addEventListener("keydown", event => {
  if (!busy && (event.key === "Enter" || event.key === " ")) {
    event.preventDefault();
    file.click();
  }
});
drop.addEventListener("dragover", event => {
  event.preventDefault();
  if (!busy) drop.classList.add("dragging");
});
drop.addEventListener("dragleave", () => drop.classList.remove("dragging"));
drop.addEventListener("drop", event => {
  event.preventDefault();
  drop.classList.remove("dragging");
  choose(event.dataTransfer.files[0]);
});
clear.addEventListener("click", () => {
  if (busy) return;
  generation++;
  resetSelection();
});

async function loadExample(key) {
  if (busy || !order.includes(key)) return;
  const seq = ++generation;
  resetSelection();
  status.textContent = "Memuat contoh…";
  try {
    const response = await fetch("/static/examples/" + key + ".jpg");
    if (!response.ok) throw Error("Contoh tidak tersedia.");
    const bytes = await response.blob();
    if (seq === generation) {
      await choose(new File([bytes], key + ".jpg", { type: "image/jpeg" }), key);
    }
  } catch (error) {
    if (seq === generation) status.textContent = error.message;
  }
}

for (const button of exampleButtons) {
  button.addEventListener("click", () => loadExample(button.dataset.example));
}

const initialExample = $("#inspect").dataset.exampleInitial;
if (order.includes(initialExample)) loadExample(initialExample);

function show(payload) {
  results.className = "result-content";
  results.replaceChildren();
  if (payload.status === "rejected") {
    state("Citra ditolak", "state-reject");
    const box = el("div", "notice rejected");
    box.append(
      el("span", "notice-kicker", "PEMERIKSAAN AWAL"),
      el("h4", "", "Citra tidak diteruskan ke model"),
      el("p", "", payload.validation.reason)
    );
    results.append(box, el("p", "validation-detail", "Pilih foto permukaan jalan untuk menjalankan prediksi."));
    return;
  }

  const messages = {
    agree: ["Model sepakat", "Kedua model memprediksi kelas yang sama.", "state-good"],
    disagree: ["Model berbeda", "Periksa kembali foto karena kedua model memilih kelas berbeda.", "state-warn"],
    uncertain: ["Confidence rendah", "Kedua model sepakat. Salah satu model memberi confidence di bawah 60%.", "state-warn"]
  };
  const message = messages[payload.status];
  if (!message) throw Error("Respons prediksi tidak dikenali.");
  state(message[0], message[2]);
  const summary = el("div", "notice " + (payload.status === "agree" ? "accepted" : "warning"));
  summary.append(el("h4", "", message[0]), el("p", "", message[1]));
  results.append(summary);

  for (const model of ["CNN", "MobileNetV2"]) {
    const prediction = payload.results[model];
    const block = el("div", "resultblock");
    const head = el("div", "model-head");
    const label = el("div", "model-label");
    head.append(el("b", "", model), el("small", "", model === "MobileNetV2" ? "Akurasi uji 80,90%" : "Akurasi uji 78,46%"));
    label.append(
      el("strong", "prediction " + prediction.label, names[prediction.label]),
      el("span", "confidence", (prediction.confidence * 100).toFixed(2) + "%")
    );
    block.append(head, label);
    for (const key of order) {
      const value = prediction.scores[key] * 100;
      const row = el("div", "score");
      const track = el("div", "track");
      const fill = el("div", "fill " + key);
      fill.style.width = Math.max(0, Math.min(100, value)) + "%";
      track.append(fill);
      row.append(el("span", "", names[key]), track, el("span", "score-pct", value.toFixed(2) + "%"));
      block.append(row);
    }
    results.append(block);
  }
  results.append(el("p", "validation-detail", "Persentase menunjukkan keyakinan model untuk foto ini. Akurasi uji dihitung dari 1.351 citra."));
}

function setBusy(active) {
  busy = active;
  run.disabled = active || !selected;
  file.disabled = active;
  clear.disabled = active;
  for (const button of exampleButtons) button.disabled = active;
  run.setAttribute("aria-busy", String(active));
  results.setAttribute("aria-busy", String(active));
  drop.classList.toggle("is-scanning", active);
  runLabel.textContent = active ? "Menganalisis foto…" : "Analisis kedua model";
}

run.addEventListener("click", async () => {
  if (!selected || busy) return;
  setBusy(true);
  state("Menganalisis…");
  idle("Sedang menganalisis…", "Pemuatan model pertama kali dapat memerlukan beberapa detik.");
  status.textContent = "Memeriksa foto dan menjalankan prediksi…";
  try {
    const data = new FormData();
    data.append("image", selected, selected.name);
    const response = await fetch("/predict", { method: "POST", body: data });
    const payload = await response.json();
    if (!response.ok) throw Error(payload.error || "Prediksi tidak dapat dijalankan.");
    show(payload);
    status.textContent = payload.status === "rejected" ? "Pemeriksaan selesai." : "Analisis selesai.";
  } catch (error) {
    state("Terjadi kesalahan", "state-reject");
    idle("Analisis belum berhasil.", "Periksa terminal atau coba foto lain.");
    status.textContent = error.message;
  } finally {
    setBusy(false);
  }
});
