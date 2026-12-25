"use strict";

const byId = (id) => document.getElementById(id);
const fileInput = byId("source-file");
const resultPanel = byId("results");
const analyzeButton = byId("analyze");
const httpButton = byId("http-test");
const demoButton = byId("demo");
const targetForm = byId("target-form");
const targetSize = byId("target-size");
const downloadJpeg = byId("download-jpeg");
const sizeChart = byId("size-chart");
const psnrChart = byId("psnr-chart");
const number = new Intl.NumberFormat("tr-TR", { maximumFractionDigits: 0 });
const decimal = new Intl.NumberFormat("tr-TR", {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});
const repeats = 5;
let activeAnalysis = null;
let imageUrls = [];
let busy = false;

function status(id, message, error = false) {
  const element = byId(id);
  element.textContent = message;
  element.dataset.error = String(error);
}

function setBusy(value) {
  busy = value;
  fileInput.disabled = value;
  analyzeButton.disabled = value || !fileInput.files.length;
  demoButton.disabled = value;
  httpButton.disabled = value;
}

function imageBlob(base64, type) {
  const binary = atob(base64);
  const bytes = Uint8Array.from(binary, (character) => character.charCodeAt(0));
  return new Blob([bytes], { type });
}

function imageUrl(blob) {
  const url = URL.createObjectURL(blob);
  imageUrls.push(url);
  return url;
}

async function readJson(response) {
  const text = await response.text();
  if (!response.ok) {
    const { detail } = JSON.parse(text);
    throw new Error(detail || `HTTP ${response.status}`);
  }
  return JSON.parse(text);
}

function renderResults(data, name) {
  activeAnalysis = data;
  const downloadName = name.replace(/\.[^.]+$/, "").replace(/[^\p{L}\p{N}_-]+/gu, "-") || "gorsel";
  byId("reference-image").src = imageUrl(imageBlob(data.reference_base64, "image/png"));
  byId("metadata").textContent =
    `${name} · ${data.width} × ${data.height} piksel · ${decimal.format(data.input_bytes / 1024)} KiB`;
  byId("scale-max").textContent = `≥ ${data.difference_limit}`;

  const tableBody = byId("rows");
  tableBody.replaceChildren();
  const selectQuality = (item) => {
    for (const result of data.results) {
      const selected = result === item;
      result.row.dataset.selected = String(selected);
      result.button.setAttribute("aria-pressed", String(selected));
    }
    byId("selected-quality").textContent = `Q${item.quality}`;
    byId("jpeg-image").src = item.jpegUrl;
    byId("difference-image").src = item.differenceUrl;
    downloadJpeg.href = item.jpegUrl;
    downloadJpeg.download = `${downloadName}-q${item.quality}.jpg`;
  };

  for (const item of data.results) {
    item.jpeg = imageBlob(item.jpeg_base64, "image/jpeg");
    item.jpegUrl = imageUrl(item.jpeg);
    item.differenceUrl = imageUrl(imageBlob(item.difference_base64, "image/png"));
    item.row = tableBody.insertRow();
    const button = document.createElement("button");
    button.type = "button";
    button.className = "quality";
    button.textContent = `Q${item.quality}`;
    button.addEventListener("click", () => selectQuality(item));
    item.button = button;
    const rowHeader = document.createElement("th");
    rowHeader.scope = "row";
    rowHeader.append(button);
    item.row.append(rowHeader);
    item.row.insertCell().textContent = decimal.format(item.jpeg_bytes / 1024);
    item.row.insertCell().textContent = decimal.format(item.mse);
    item.row.insertCell().textContent = item.psnr_db === null ? "∞" : decimal.format(item.psnr_db);
    item.httpCell = item.row.insertCell();
    item.httpCell.textContent = "—";
  }

  selectQuality(data.results[0]);
  status("target-status", "");
  byId("psnr-note").hidden = data.results.every((item) => item.psnr_db !== null);
  resultPanel.hidden = false;
  drawCharts();
  status("http-status", "");
}

async function analyze(getImage, name) {
  if (busy) return;
  setBusy(true);
  activeAnalysis = null;
  resultPanel.hidden = true;
  imageUrls.forEach((url) => URL.revokeObjectURL(url));
  imageUrls = [];
  status("status", "Görüntü analiz ediliyor…");
  try {
    const image = await getImage();
    const response = await fetch("/api/analyze", { method: "POST", body: image });
    renderResults(await readJson(response), name);
    status("status", "");
  } catch (error) {
    activeAnalysis = null;
    resultPanel.hidden = true;
    status("status", error.message || "Analiz tamamlanamadı.", true);
  } finally {
    setBusy(false);
  }
}

fileInput.addEventListener("change", () => setBusy(false));
byId("analysis-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const file = fileInput.files[0];
  if (file) analyze(() => file, file.name);
});
demoButton.addEventListener("click", () => analyze(async () => {
  const response = await fetch("/api/panel-demo");
  if (!response.ok) await readJson(response);
  return response.blob();
}, "kodim23.png"));

targetSize.addEventListener("input", () => status("target-status", ""));

targetForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!activeAnalysis) return;

  const value = targetSize.value.trim();
  const limit = Number(value.replace(",", ".")) * 1024;
  if (!/^\d+(?:[.,]\d+)?$/.test(value) || !Number.isFinite(limit) || limit <= 0) {
    status("target-status", "Sıfırdan büyük bir boyut gir. Örnek 18 veya 18,5 KiB.", true);
    return;
  }

  const { results } = activeAnalysis;
  const psnr = (item) => item.psnr_db ?? Infinity;
  const [recommended] = results
    .filter((item) => item.jpeg_bytes <= limit)
    .sort((first, second) => psnr(second) - psnr(first) || first.jpeg_bytes - second.jpeg_bytes);

  if (!recommended) {
    const smallest = Math.min(...results.map((item) => item.jpeg_bytes));
    status("target-status",
      `Denenen ayarların hiçbiri hedefe uymadı. En küçük çıktı ${decimal.format(smallest / 1024)} KiB.`,
      true);
    return;
  }

  recommended.button.click();
  const score = recommended.psnr_db === null ? "∞ dB" : `${decimal.format(recommended.psnr_db)} dB`;
  status("target-status",
    `Öneri Q${recommended.quality} · ${decimal.format(recommended.jpeg_bytes / 1024)} KiB · ${score}. Hedefe uyan ayarlar içinde en yüksek PSNR.`);
});

async function measure(jpeg) {
  const start = performance.now();
  const response = await fetch("/api/upload-test", {
    method: "POST",
    headers: { "Content-Type": "image/jpeg" },
    body: jpeg,
  });
  const body = await response.text();
  const elapsed = performance.now() - start;
  if (!response.ok || JSON.parse(body).received_bytes !== jpeg.size) {
    throw new Error("HTTP yanıtı veya alınan bayt sayısı doğrulanamadı.");
  }
  return elapsed;
}

httpButton.addEventListener("click", async () => {
  if (busy || !activeAnalysis) return;
  const { results } = activeAnalysis;
  const samples = results.map(() => []);
  setBusy(true);
  results.forEach((item) => { item.httpCell.textContent = "—"; });
  status("http-status", "HTTP testi hazırlanıyor…");

  try {
    await measure(results[0].jpeg);
    for (let round = 0; round < repeats; round++) {
      for (let offset = 0; offset < results.length; offset++) {
        const index = (round + offset) % results.length;
        samples[index].push(await measure(results[index].jpeg));
      }
      status("http-status", `HTTP testi · ${round + 1}/${repeats} tur tamamlandı`);
    }

    for (const [index, item] of results.entries()) {
      const sorted = samples[index].slice().sort((a, b) => a - b);
      item.httpCell.textContent = decimal.format(sorted[Math.floor(repeats / 2)]);
    }
    status("http-status", "20 istek ölçüldü. Her kalite için beş isteğin medyanı gösteriliyor.");
  } catch (error) {
    status("http-status", error.message || "HTTP testi tamamlanamadı.", true);
  } finally {
    setBusy(false);
  }
});

function drawPlot(canvas, unit, values, label, color) {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (!width || !height) return;

  const pixelRatio = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * pixelRatio);
  canvas.height = Math.round(height * pixelRatio);
  const context = canvas.getContext("2d");
  context.scale(pixelRatio, pixelRatio);
  context.font = "12px system-ui";
  const xStart = 55;
  const xEnd = width - 15;
  const yTop = 30;
  const yBottom = height - 27;
  const finite = values.filter(Number.isFinite);
  const yMax = finite.length ? Math.max(4, Math.ceil(Math.max(...finite) / 4) * 4) : 4;
  const x = (index) => xStart + (xEnd - xStart) * ((index + 0.5) / values.length);
  const y = (value) => yBottom - (yBottom - yTop) * value / yMax;

  context.fillStyle = "#52443c";
  context.textAlign = "left";
  context.fillText(unit, xStart, 14);
  for (let step = 0; step <= 4; step++) {
    const tick = step * yMax / 4;
    context.beginPath();
    context.strokeStyle = "#e4d1c0";
    context.moveTo(xStart, y(tick));
    context.lineTo(xEnd, y(tick));
    context.stroke();
    context.textAlign = "right";
    context.fillText(number.format(tick), xStart - 9, y(tick) + 4);
  }
  context.textAlign = "center";
  for (const [index, value] of values.entries()) {
    context.fillStyle = "#496074";
    context.fillText(label[index], x(index), height - 7);
    if (!Number.isFinite(value)) continue;
    context.fillStyle = color;
    context.fillRect(x(index) - 13, y(value), 26, yBottom - y(value));
  }
}

function drawCharts() {
  if (!activeAnalysis) return;
  const ordered = activeAnalysis.results.slice().reverse();
  const labels = ordered.map((item) => `Q${item.quality}`);
  drawPlot(sizeChart, "KiB", ordered.map((item) => item.jpeg_bytes / 1024), labels, "#68151e");
  drawPlot(psnrChart, "dB", ordered.map((item) => item.psnr_db), labels, "#0f3d3a");
}
new ResizeObserver(drawCharts).observe(sizeChart);
