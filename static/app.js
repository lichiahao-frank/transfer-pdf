const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("fileInput");
const fileList = document.getElementById("fileList");
const fileItems = document.getElementById("fileItems");
const fileCount = document.getElementById("fileCount");
const selectAll = document.getElementById("selectAll");
const btnDownloadSelected = document.getElementById("btnDownloadSelected");
const btnDownloadAll = document.getElementById("btnDownloadAll");
const ocrLangSelect = document.getElementById("ocrLang");
const selectedLangsDiv = document.getElementById("selectedLangs");

let currentBatchId = null;
let pollingTimer = null;
let selectedLangs = ["eng"];

// --- Language selector ---
async function loadLanguages() {
  try {
    const res = await fetch("/api/languages");
    const data = await res.json();
    ocrLangSelect.innerHTML = "";
    const langNames = {
      eng: "English",
      chi_tra: "繁體中文",
      chi_sim: "简体中文",
      jpn: "日本語",
      kor: "한국어",
      fra: "Français",
      deu: "Deutsch",
      spa: "Español",
      ita: "Italiano",
      por: "Português",
      rus: "Русский",
      ara: "العربية",
      hin: "हिन्दी",
      tha: "ไทย",
      vie: "Tiếng Việt",
    };
    for (const lang of data.languages) {
      if (lang === "osd" || lang === "snum") continue;
      const opt = document.createElement("option");
      opt.value = lang;
      opt.textContent = langNames[lang] || lang;
      ocrLangSelect.appendChild(opt);
    }
    renderLangTags();
  } catch {
    // fallback
  }
}

ocrLangSelect.addEventListener("change", () => {
  const val = ocrLangSelect.value;
  if (val && !selectedLangs.includes(val)) {
    selectedLangs.push(val);
    renderLangTags();
  }
  ocrLangSelect.value = "";
});

function renderLangTags() {
  selectedLangsDiv.innerHTML = "";
  for (const lang of selectedLangs) {
    const tag = document.createElement("span");
    tag.className = "lang-tag";
    tag.innerHTML = `${lang} <button data-lang="${lang}">&times;</button>`;
    selectedLangsDiv.appendChild(tag);
  }
  selectedLangsDiv.querySelectorAll("button").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedLangs = selectedLangs.filter((l) => l !== btn.dataset.lang);
      if (selectedLangs.length === 0) selectedLangs = ["eng"];
      renderLangTags();
    });
  });
}

// --- Drag and drop ---
dropzone.addEventListener("click", () => fileInput.click());

dropzone.addEventListener("dragover", (e) => {
  e.preventDefault();
  dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", () => {
  dropzone.classList.remove("dragover");
});

dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("dragover");
  if (e.dataTransfer.files.length > 0) {
    uploadFiles(e.dataTransfer.files);
  }
});

fileInput.addEventListener("change", () => {
  if (fileInput.files.length > 0) {
    uploadFiles(fileInput.files);
    fileInput.value = "";
  }
});

// --- Upload ---
async function uploadFiles(files) {
  const formData = new FormData();
  for (const file of files) {
    formData.append("files", file);
  }
  formData.append("ocr_lang", selectedLangs.join("+"));

  fileList.hidden = false;
  fileItems.innerHTML = "";
  btnDownloadSelected.disabled = true;
  btnDownloadAll.disabled = true;

  // Show uploading state
  for (const file of files) {
    appendFileItem({ name: file.name, status: "uploading", file_id: "" });
  }

  try {
    const res = await fetch("/api/convert", {
      method: "POST",
      body: formData,
    });
    const data = await res.json();
    if (!res.ok) {
      showError(data.detail || "上傳失敗");
      return;
    }
    currentBatchId = data.batch_id;
    renderFiles(data.files);
    startPolling();
  } catch (err) {
    showError("上傳失敗: " + err.message);
  }
}

function appendFileItem(info) {
  const div = document.createElement("div");
  div.className = "file-item";
  div.innerHTML = `
    <input type="checkbox" checked>
    <div class="file-info">
      <div class="file-name" title="${info.name}">${info.name}</div>
      <div class="file-status">${statusText(info.status)}</div>
      <div class="progress-bar"><div class="progress-bar-fill" style="width: ${progressWidth(info.status)}"></div></div>
    </div>
    <div class="file-download"></div>
  `;
  fileItems.appendChild(div);
}

function renderFiles(files) {
  fileItems.innerHTML = "";
  let doneCount = 0;
  for (const f of files) {
    const div = document.createElement("div");
    div.className = "file-item";
    div.dataset.fileId = f.file_id;

    const isDone = f.status === "done";
    const isError = f.status === "error";
    if (isDone) doneCount++;

    div.innerHTML = `
      <input type="checkbox" checked>
      <div class="file-info">
        <div class="file-name" title="${f.name}">${f.name}</div>
        <div class="file-status ${f.status}">${statusText(f.status, f.error)}</div>
        <div class="progress-bar"><div class="progress-bar-fill ${f.status}" style="width: ${progressWidth(f.status)}"></div></div>
      </div>
      <div class="file-download">
        ${isDone ? `<a href="/api/download/${currentBatchId}/${f.file_id}" title="下載 PDF">&#11015;</a>` : ""}
      </div>
    `;
    fileItems.appendChild(div);
  }

  fileCount.textContent = `${doneCount}/${files.length} 完成`;
  updateButtons(files);
}

function statusText(status, error) {
  const map = {
    uploading: "上傳中...",
    queued: "等待轉換...",
    processing: "轉換中...",
    done: "完成",
    error: "錯誤" + (error ? `: ${error}` : ""),
  };
  return map[status] || status;
}

function progressWidth(status) {
  const map = { uploading: "20%", queued: "10%", processing: "60%", done: "100%", error: "100%" };
  return map[status] || "0%";
}

function updateButtons(files) {
  const hasDone = files.some((f) => f.status === "done");
  btnDownloadAll.disabled = !hasDone;
  btnDownloadSelected.disabled = !hasDone;
}

// --- Polling ---
function startPolling() {
  stopPolling();
  pollingTimer = setInterval(async () => {
    try {
      const res = await fetch(`/api/status/${currentBatchId}`);
      const data = await res.json();
      renderFiles(data.files);

      const allDone = data.files.every((f) => f.status === "done" || f.status === "error");
      if (allDone) stopPolling();
    } catch {
      // ignore polling errors
    }
  }, 1500);
}

function stopPolling() {
  if (pollingTimer) {
    clearInterval(pollingTimer);
    pollingTimer = null;
  }
}

// --- Select all ---
selectAll.addEventListener("change", () => {
  fileItems.querySelectorAll('input[type="checkbox"]').forEach((cb) => {
    cb.checked = selectAll.checked;
  });
});

// --- Download ---
btnDownloadAll.addEventListener("click", () => {
  if (currentBatchId) {
    window.location.href = `/api/download/${currentBatchId}/all`;
  }
});

btnDownloadSelected.addEventListener("click", () => {
  const items = fileItems.querySelectorAll(".file-item");
  items.forEach((item) => {
    const cb = item.querySelector('input[type="checkbox"]');
    const link = item.querySelector("a");
    if (cb && cb.checked && link) {
      // Trigger download via hidden iframe to handle multiple downloads
      const iframe = document.createElement("iframe");
      iframe.style.display = "none";
      iframe.src = link.href;
      document.body.appendChild(iframe);
      setTimeout(() => iframe.remove(), 10000);
    }
  });
});

function showError(msg) {
  fileItems.innerHTML = `<div class="file-item"><div class="file-info"><div class="file-status error">${msg}</div></div></div>`;
}

// Init
loadLanguages();
renderLangTags();
