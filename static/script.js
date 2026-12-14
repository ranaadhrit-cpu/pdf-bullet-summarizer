const form = document.getElementById("uploadForm");
const input = document.getElementById("pdfInput");
const dropZone = document.getElementById("dropZone");
const fileRow = document.getElementById("fileRow");
const fileName = document.getElementById("fileName");
const fileSize = document.getElementById("fileSize");
const button = document.getElementById("summarizeBtn");
const statusBox = document.getElementById("status");
const result = document.getElementById("result");
const summaryText = document.getElementById("summaryText");

function formatSize(bytes) {
  return bytes < 1024 * 1024 ? `${(bytes / 1024).toFixed(1)} KB` : `${(bytes / 1024 / 1024).toFixed(2)} MB`;
}
function setFile(file) {
  if (!file) return;
  if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
    statusBox.textContent = "Please select a PDF file.";
    statusBox.className = "status error";
    input.value = "";
    return;
  }
  if (file.size > 20 * 1024 * 1024) {
    statusBox.textContent = "This file is larger than 20 MB.";
    statusBox.className = "status error";
    input.value = "";
    return;
  }
  fileName.textContent = file.name;
  fileSize.textContent = formatSize(file.size);
  fileRow.hidden = false;
  dropZone.hidden = true;
  button.disabled = false;
  statusBox.textContent = "";
  statusBox.className = "status";
  result.hidden = true;
}
input.addEventListener("change", () => setFile(input.files[0]));
document.getElementById("removeFile").addEventListener("click", () => {
  input.value = "";
  fileRow.hidden = true;
  dropZone.hidden = false;
  button.disabled = true;
  result.hidden = true;
  statusBox.textContent = "";
});
["dragenter", "dragover"].forEach(evt => dropZone.addEventListener(evt, e => {
  e.preventDefault(); dropZone.classList.add("dragover");
}));
["dragleave", "drop"].forEach(evt => dropZone.addEventListener(evt, e => {
  e.preventDefault(); dropZone.classList.remove("dragover");
}));
dropZone.addEventListener("drop", e => {
  const file = e.dataTransfer.files[0];
  if (file) {
    const transfer = new DataTransfer();
    transfer.items.add(file);
    input.files = transfer.files;
    setFile(file);
  }
});

form.addEventListener("submit", async e => {
  e.preventDefault();
  const file = input.files[0];
  if (!file) return;
  const data = new FormData();
  data.append("pdf", file);
  button.disabled = true;
  button.innerHTML = "<span>Reading and summarizing…</span><span>•••</span>";
  statusBox.className = "status";
  statusBox.textContent = "Please wait. Larger documents may take a little longer.";
  result.hidden = true;

  try {
    const response = await fetch("/summarize", { method: "POST", body: data });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Something went wrong.");
    renderSummary(payload.summary);
    result.hidden = false;
    statusBox.textContent = "Your summary is ready.";
  } catch (err) {
    statusBox.textContent = err.message;
    statusBox.className = "status error";
  } finally {
    button.disabled = false;
    button.innerHTML = "<span>Summarize PDF</span><span aria-hidden=\"true\">→</span>";
  }
});

function renderSummary(text) {
  // Render model output as text, not HTML, to avoid injecting markup from a document.
  summaryText.replaceChildren();
  const lines = text.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
  let list = null;
  for (const line of lines) {
    const cleaned = line.replace(/^[-*•]\s*/, "").replace(/^\d+[.)]\s*/, "");
    const isBullet = /^[-*•]\s/.test(line) || /^\d+[.)]\s/.test(line);
    if (isBullet) {
      if (!list) { list = document.createElement("ul"); summaryText.appendChild(list); }
      const li = document.createElement("li");
      li.textContent = cleaned;
      list.appendChild(li);
    } else {
      list = null;
      const heading = document.createElement("h3");
      heading.textContent = line.replace(/^#+\s*/, "");
      summaryText.appendChild(heading);
    }
  }
}
document.getElementById("copyBtn").addEventListener("click", async () => {
  await navigator.clipboard.writeText(summaryText.innerText);
  document.getElementById("copyBtn").textContent = "Copied!";
  setTimeout(() => document.getElementById("copyBtn").textContent = "Copy summary", 1500);
});
