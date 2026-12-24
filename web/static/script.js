document.addEventListener('DOMContentLoaded', () => {
  // Elements
  const chatMessages = document.getElementById('chatMessages');
  const chatForm = document.getElementById('chatForm');
  const userInput = document.getElementById('userInput');
  const sendBtn = document.getElementById('sendBtn');
  const clearChatBtn = document.getElementById('clearChatBtn');
  const welcomeCard = document.getElementById('welcomeCard');
  const toolList = document.getElementById('toolList');
  const toolsCount = document.getElementById('toolsCount');
  const fileList = document.getElementById('fileList');
  const refreshFilesBtn = document.getElementById('refreshFilesBtn');
  const providerSelect = document.getElementById('providerSelect');
  const modelSelect = document.getElementById('modelSelect');
  
  // Attach & Upload Elements
  const attachBtn = document.getElementById('attachBtn');
  const inlineFileInput = document.getElementById('inlineFileInput');
  const openUploadBtn = document.getElementById('openUploadBtn');
  const uploadModal = document.getElementById('uploadModal');
  const closeUploadModalBtn = document.getElementById('closeUploadModalBtn');
  const cancelUploadBtn = document.getElementById('cancelUploadBtn');
  const dropZone = document.getElementById('dropZone');
  const modalFileInput = document.getElementById('modalFileInput');
  const uploadSelectedFiles = document.getElementById('uploadSelectedFiles');
  const selectedFilesCount = document.getElementById('selectedFilesCount');
  const selectedFilesList = document.getElementById('selectedFilesList');
  const startReviewBtn = document.getElementById('startReviewBtn');
  const uploadProgressBox = document.getElementById('uploadProgressBox');
  const uploadProgressText = document.getElementById('uploadProgressText');
  const uploadAlert = document.getElementById('uploadAlert');

  // API Key Modal Elements
  const keyModal = document.getElementById('keyModal');
  const openKeyModalBtn = document.getElementById('openKeyModalBtn');
  const closeKeyModalBtn = document.getElementById('closeKeyModalBtn');
  const cancelModalBtn = document.getElementById('cancelModalBtn');
  const saveKeyBtn = document.getElementById('saveKeyBtn');
  const groqApiKeyInput = document.getElementById('groqApiKeyInput');
  const geminiApiKeyInput = document.getElementById('geminiApiKeyInput');
  const keyStatusIndicator = document.getElementById('keyStatusIndicator');
  const keyStatusText = document.getElementById('keyStatusText');
  const modalAlert = document.getElementById('modalAlert');
  const tabBtns = document.querySelectorAll('.tab-btn');
  const tabGroq = document.getElementById('tabGroq');
  const tabGemini = document.getElementById('tabGemini');

  // File Modal Elements
  const fileModal = document.getElementById('fileModal');
  const fileModalTitle = document.getElementById('fileModalTitle');
  const fileModalContent = document.getElementById('fileModalContent');
  const closeFileModalBtn = document.getElementById('closeFileModalBtn');
  const closeFileModalBottomBtn = document.getElementById('closeFileModalBottomBtn');
  const downloadFileBtn = document.getElementById('downloadFileBtn');

  let activeTab = 'groq';
  let configData = null;
  let conversationHistory = [];
  let isGenerating = false;
  let selectedFiles = [];

  // Configure marked for Markdown
  if (window.marked) {
    marked.setOptions({
      highlight: function(code, lang) {
        if (window.hljs) {
          const language = hljs.getLanguage(lang) ? lang : 'plaintext';
          return hljs.highlight(code, { language }).value;
        }
        return code;
      },
      breaks: true,
      gfm: true
    });
  }

  // Auto-resize textarea
  userInput.addEventListener('input', () => {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 160) + 'px';
  });

  // Handle enter key submit
  userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      chatForm.dispatchEvent(new Event('submit'));
    }
  });

  // Prompt chips
  document.querySelectorAll('.prompt-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      userInput.value = chip.dataset.prompt;
      userInput.style.height = 'auto';
      userInput.focus();
    });
  });

  // Provider Tab switching in Modal
  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      tabBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeTab = btn.dataset.tab;
      if (activeTab === 'groq') {
        tabGroq.style.display = 'block';
        tabGemini.style.display = 'none';
        groqApiKeyInput.focus();
      } else {
        tabGroq.style.display = 'none';
        tabGemini.style.display = 'block';
        geminiApiKeyInput.focus();
      }
      modalAlert.style.display = 'none';
    });
  });

  // Update Model Select based on Provider
  function updateModelOptions() {
    if (!configData) return;
    const provider = providerSelect.value;
    const providerInfo = configData.providers[provider];
    modelSelect.innerHTML = '';
    
    if (providerInfo && providerInfo.models) {
      providerInfo.models.forEach(m => {
        const opt = document.createElement('option');
        opt.value = m.id;
        opt.textContent = m.name;
        modelSelect.appendChild(opt);
      });
    }

    updateKeyIndicator();
  }

  function updateKeyIndicator() {
    if (!configData) return;
    const provider = providerSelect.value;
    const providerInfo = configData.providers[provider];
    const dot = keyStatusIndicator.querySelector('.status-dot');
    
    if (providerInfo && providerInfo.has_key) {
      dot.classList.add('active');
      keyStatusText.textContent = `${provider.toUpperCase()} Key: ${providerInfo.masked_key}`;
    } else {
      dot.classList.remove('active');
      keyStatusText.textContent = `${provider.toUpperCase()} Key Belum Diset`;
    }
  }

  providerSelect.addEventListener('change', () => {
    updateModelOptions();
  });

  // Fetch initial config
  async function checkConfig() {
    try {
      const res = await fetch('/api/config');
      configData = await res.json();

      if (configData.default_provider) {
        providerSelect.value = configData.default_provider;
      }
      
      updateModelOptions();

      const hasAnyKey = configData.providers.groq.has_key || configData.providers.gemini.has_key;
      if (!hasAnyKey) {
        openKeyModal();
      }
    } catch (e) {
      console.error("Config check error", e);
    }
  }

  // Fetch tools
  async function loadTools() {
    try {
      const res = await fetch('/api/tools');
      const data = await res.json();
      toolList.innerHTML = '';
      toolsCount.textContent = data.tools.length;

      const toolIcons = {
        'review_document_file': '🎓',
        'search_web': '🔍',
        'calculate_math': '🧮',
        'get_current_time': '⏰',
        'save_note_or_file': '💾',
        'read_workspace_file': '📖',
        'list_workspace_files': '📂'
      };

      data.tools.forEach(t => {
        const item = document.createElement('div');
        item.className = 'tool-item';
        item.title = t.description;
        item.innerHTML = `
          <div class="tool-item-icon">${toolIcons[t.name] || '⚡'}</div>
          <div class="tool-item-info">
            <span class="tool-item-name">${t.name}</span>
            <span class="tool-item-desc">${t.description}</span>
          </div>
        `;
        toolList.appendChild(item);
      });
    } catch (e) {
      console.error("Tools load error", e);
    }
  }

  // Fetch workspace files
  async function loadWorkspaceFiles() {
    try {
      const res = await fetch('/api/workspace');
      const data = await res.json();
      fileList.innerHTML = '';

      if (!data.files || data.files.length === 0) {
        fileList.innerHTML = '<div class="empty-state">Belum ada file di workspace.</div>';
        return;
      }

      data.files.forEach(file => {
        const item = document.createElement('div');
        item.className = 'file-item';
        const isDocx = file.name.endsWith('.docx');
        const icon = isDocx ? '📘' : '📄';
        item.innerHTML = `
          <span class="file-item-name">${icon} ${file.name}</span>
          <span class="file-item-size">${(file.size / 1024).toFixed(1)} KB</span>
        `;
        item.addEventListener('click', () => {
          if (isDocx) {
            window.location.href = `/api/download/${encodeURIComponent(file.name)}`;
          } else {
            viewFile(file.name);
          }
        });
        fileList.appendChild(item);
      });
    } catch (e) {
      console.error("Workspace load error", e);
    }
  }

  async function viewFile(filename) {
    try {
      const res = await fetch(`/api/workspace/${encodeURIComponent(filename)}`);
      const data = await res.json();
      fileModalTitle.textContent = `📄 ${data.filename}`;
      fileModalContent.textContent = data.content;
      downloadFileBtn.href = `/api/download/${encodeURIComponent(filename)}`;
      downloadFileBtn.style.display = 'inline-flex';
      fileModal.style.display = 'flex';
      if (window.hljs) hljs.highlightElement(fileModalContent);
    } catch (e) {
      alert("Gagal membaca file: " + e.message);
    }
  }

  // Modals handling
  function openKeyModal() {
    keyModal.style.display = 'flex';
    const currProvider = providerSelect.value;
    const targetTab = document.querySelector(`.tab-btn[data-tab="${currProvider}"]`);
    if (targetTab) targetTab.click();
  }
  function closeKeyModal() {
    keyModal.style.display = 'none';
    modalAlert.style.display = 'none';
  }

  openKeyModalBtn.addEventListener('click', openKeyModal);
  closeKeyModalBtn.addEventListener('click', closeKeyModal);
  cancelModalBtn.addEventListener('click', closeKeyModal);

  closeFileModalBtn.addEventListener('click', () => fileModal.style.display = 'none');
  closeFileModalBottomBtn.addEventListener('click', () => fileModal.style.display = 'none');

  // Save API Key
  saveKeyBtn.addEventListener('click', async () => {
    const inputElem = activeTab === 'groq' ? groqApiKeyInput : geminiApiKeyInput;
    const key = inputElem.value.trim();
    if (!key) {
      showAlert(`Harap masukkan ${activeTab.toUpperCase()} API Key yang valid.`, "error");
      return;
    }
    saveKeyBtn.disabled = true;
    saveKeyBtn.textContent = "Menyimpan...";

    try {
      const res = await fetch('/api/set-key', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: activeTab, api_key: key })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Gagal menyimpan API Key");

      showAlert(`${activeTab.toUpperCase()} API Key berhasil disimpan!`, "success");
      inputElem.value = '';
      setTimeout(async () => {
        closeKeyModal();
        providerSelect.value = activeTab;
        await checkConfig();
      }, 1000);
    } catch (err) {
      showAlert(err.message, "error");
    } finally {
      saveKeyBtn.disabled = false;
      saveKeyBtn.textContent = "Simpan API Key";
    }
  });

  function showAlert(msg, type) {
    modalAlert.textContent = msg;
    modalAlert.className = `alert-box ${type}`;
    modalAlert.style.display = 'block';
  }

  // Refresh files
  refreshFilesBtn.addEventListener('click', loadWorkspaceFiles);

  // Clear Chat
  clearChatBtn.addEventListener('click', () => {
    if (confirm("Hapus seluruh percakapan?")) {
      conversationHistory = [];
      chatMessages.innerHTML = '';
      if (welcomeCard) chatMessages.appendChild(welcomeCard);
    }
  });

  // --- UPLOAD & DOCUMENT REVIEW HANDLING ---
  function openUploadModal() {
    uploadModal.style.display = 'flex';
    selectedFiles = [];
    renderSelectedFilesList();
    uploadProgressBox.style.display = 'none';
    uploadAlert.style.display = 'none';
  }
  function closeUploadModal() {
    uploadModal.style.display = 'none';
  }

  openUploadBtn.addEventListener('click', openUploadModal);
  closeUploadModalBtn.addEventListener('click', closeUploadModal);
  cancelUploadBtn.addEventListener('click', closeUploadModal);

  // Dropzone click
  dropZone.addEventListener('click', () => modalFileInput.click());
  modalFileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      addFilesToSelected(Array.from(e.target.files));
      modalFileInput.value = '';
    }
  });

  // Inline paperclip button
  attachBtn.addEventListener('click', () => inlineFileInput.click());
  inlineFileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
      const filesToProcess = Array.from(e.target.files);
      inlineFileInput.value = '';
      handleDirectUploadAndReview(filesToProcess);
    }
  });

  // Drag and drop events
  ['dragenter', 'dragover'].forEach(eventName => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropZone.classList.add('dragover');
    });
  });
  ['dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, (e) => {
      e.preventDefault();
      dropZone.classList.remove('dragover');
    });
  });
  dropZone.addEventListener('drop', (e) => {
    if (e.dataTransfer.files.length > 0) {
      addFilesToSelected(Array.from(e.dataTransfer.files));
    }
  });

  function addFilesToSelected(newFiles) {
    newFiles.forEach(file => {
      // Limit to 4 files and prevent duplicates by name and size
      if (selectedFiles.length < 4 && !selectedFiles.some(f => f.name === file.name && f.size === file.size)) {
        selectedFiles.push(file);
      }
    });
    renderSelectedFilesList();
  }

  function removeSelectedFile(index) {
    selectedFiles.splice(index, 1);
    renderSelectedFilesList();
  }

  function renderSelectedFilesList() {
    selectedFilesList.innerHTML = '';
    selectedFilesCount.textContent = selectedFiles.length;

    if (selectedFiles.length === 0) {
      uploadSelectedFiles.style.display = 'none';
      startReviewBtn.disabled = true;
      return;
    }

    uploadSelectedFiles.style.display = 'block';
    startReviewBtn.disabled = false;

    selectedFiles.forEach((file, idx) => {
      const item = document.createElement('div');
      item.className = 'selected-file-item';

      const isPrimary = idx === 0;
      const roleText = isPrimary ? 'Dokumen Utama' : `Pembanding #${idx}`;
      const badgeClass = isPrimary ? 'badge-primary-doc' : 'badge-compare-doc';

      item.innerHTML = `
        <div class="selected-file-left">
          <span class="file-role-badge ${badgeClass}">${roleText}</span>
          <div class="selected-file-info">
            <span class="selected-file-name" title="${file.name}">${file.name}</span>
            <span class="selected-file-size">${(file.size / 1024).toFixed(1)} KB</span>
          </div>
        </div>
        <button class="remove-file-btn" title="Hapus file ini" data-index="${idx}">✕</button>
      `;

      item.querySelector('.remove-file-btn').addEventListener('click', (ev) => {
        ev.stopPropagation();
        removeSelectedFile(idx);
      });

      selectedFilesList.appendChild(item);
    });
  }

  startReviewBtn.addEventListener('click', () => {
    if (selectedFiles.length === 0) return;
    const filesToUpload = [...selectedFiles];
    closeUploadModal();
    handleDirectUploadAndReview(filesToUpload);
  });

  async function handleDirectUploadAndReview(files) {
    if (!files || files.length === 0) return;
    if (welcomeCard && welcomeCard.parentNode) welcomeCard.remove();

    const isMulti = files.length > 1;

    // Append User Notice
    if (!isMulti) {
      appendMessage('user', `📄 [Mengunggah Berkas]: ${files[0].name}\nMohon identifikasi apakah dokumen ini Buku atau Jurnal, lalu susun ulasan akademisnya (CBR/CJR) lengkap ke file Word (.docx).`);
    } else {
      let fileListNotice = files.map((f, i) => `${i + 1}. **${f.name}** (${i === 0 ? 'Dokumen Utama' : 'Dokumen Pembanding #' + i})`).join('\n');
      appendMessage('user', `📚 **[Review Komparatif Multi-Dokumen]** (${files.length} Berkas):\n${fileListNotice}\n\nMohon lakukan review komparatif mendalam antara dokumen utama dan dokumen pembanding, lalu simpan ke Word (.docx).`);
    }

    // Thinking Indicator
    const thinkingRow = createThinkingIndicator();
    const statusSpan = thinkingRow.querySelector('span');
    if (!isMulti) {
      statusSpan.textContent = `Menganalisis dokumen "${files[0].name}" & mengekstrak konten...`;
    } else {
      statusSpan.textContent = `Menganalisis ${files.length} dokumen komparatif & mengekstrak seluruh teks...`;
    }
    chatMessages.appendChild(thinkingRow);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    const formData = new FormData();
    files.forEach(f => {
      formData.append('files', f);
    });
    formData.append('provider', providerSelect.value);
    formData.append('model', modelSelect.value);

    // Optional Cover Identity Inputs
    const fieldKeys = {
      coverNama: 'nama',
      coverNim: 'nim',
      coverKelas: 'kelas',
      coverDosen: 'dosen',
      coverProdi: 'prodi',
      coverJurusan: 'jurusan',
      coverFakultas: 'fakultas',
      coverUniversitas: 'universitas'
    };
    Object.entries(fieldKeys).forEach(([elemId, formKey]) => {
      const el = document.getElementById(elemId);
      if (el && el.value.trim()) {
        formData.append(formKey, el.value.trim());
      }
    });

    try {
      const res = await fetch('/api/upload-and-review', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      thinkingRow.remove();

      if (!res.ok) {
        throw new Error(data.detail || "Gagal memproses review dokumen.");
      }

      // Append Assistant Message with Review & Download Card
      appendMessage('agent', data.review_markdown, [], data.docx_filename, data.doc_label);

      // Refresh workspace
      loadWorkspaceFiles();

    } catch (err) {
      thinkingRow.remove();
      appendMessage('agent', `⚠️ **Gagal mereview dokumen:** ${err.message}`);
    } finally {
      chatMessages.scrollTop = chatMessages.scrollHeight;
    }
  }

  // --- CHAT SUBMISSION ---
  chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (isGenerating) return;

    const text = userInput.value.trim();
    if (!text) return;

    if (welcomeCard && welcomeCard.parentNode) {
      welcomeCard.remove();
    }

    // Append User Message
    appendMessage('user', text);
    userInput.value = '';
    userInput.style.height = 'auto';

    // Show Thinking indicator
    const thinkingRow = createThinkingIndicator();
    chatMessages.appendChild(thinkingRow);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    isGenerating = true;
    sendBtn.disabled = true;

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          history: conversationHistory,
          provider: providerSelect.value,
          model: modelSelect.value
        })
      });

      const data = await res.json();
      thinkingRow.remove();

      if (!res.ok) {
        throw new Error(data.detail || "Terjadi kesalahan saat memproses permintaan.");
      }

      // Check if any tool generated a docx file
      let docxFilename = null;
      if (data.tool_events) {
        data.tool_events.forEach(te => {
          if (te.tool === 'review_document_file' && te.result.includes('.docx')) {
            const match = te.result.match(/`([^`]+\.docx)`/);
            if (match) docxFilename = match[1];
          }
        });
      }

      // Append Assistant Message with Tool Events
      appendMessage('agent', data.reply, data.tool_events, docxFilename);

      // Update local history
      conversationHistory.push({ role: 'user', content: text });
      conversationHistory.push({ role: 'assistant', content: data.reply });

      // Refresh workspace file list in case agent created files
      loadWorkspaceFiles();

    } catch (err) {
      thinkingRow.remove();
      appendMessage('agent', `⚠️ **Error:** ${err.message}\n\n*Jika API Key belum diset, klik tombol **Pengaturan API Key** di pojok kiri bawah.*`);
    } finally {
      isGenerating = false;
      sendBtn.disabled = false;
      chatMessages.scrollTop = chatMessages.scrollHeight;
    }
  });

  function appendMessage(role, text, toolEvents = [], docxFilename = null, docLabel = null) {
    const row = document.createElement('div');
    row.className = `message-row ${role}-row`;

    const avatar = document.createElement('div');
    avatar.className = `avatar ${role}-avatar`;
    avatar.textContent = role === 'user' ? '👤' : '🎓';

    const content = document.createElement('div');
    content.className = 'message-content';

    // If agent executed tools, display collapsible tool cards first
    if (toolEvents && toolEvents.length > 0) {
      toolEvents.forEach(te => {
        const card = document.createElement('div');
        card.className = 'tool-event-card';

        const toolIcons = {
          'review_document_file': '🎓 Auto Document Review',
          'search_web': '🔍 Web Search',
          'calculate_math': '🧮 Calculator',
          'get_current_time': '⏰ Time Check',
          'save_note_or_file': '💾 File Saved',
          'read_workspace_file': '📖 File Read',
          'list_workspace_files': '📂 List Files'
        };

        const title = toolIcons[te.tool] || `⚡ ${te.tool}`;

        card.innerHTML = `
          <div class="tool-event-header">
            <span class="tool-event-title">${title}</span>
            <span style="font-size:11px; color:var(--text-muted); cursor:pointer;">▼ Detail</span>
          </div>
          <div class="tool-event-body" style="display:none;">
<b>Argumen:</b>
${JSON.stringify(te.args, null, 2)}

<b>Output:</b>
${te.result.length > 500 ? te.result.substring(0, 500) + '...' : te.result}
          </div>
        `;

        const header = card.querySelector('.tool-event-header');
        const body = card.querySelector('.tool-event-body');
        header.addEventListener('click', () => {
          const isShown = body.style.display !== 'none';
          body.style.display = isShown ? 'none' : 'block';
          header.querySelector('span:last-child').textContent = isShown ? '▼ Detail' : '▲ Tutup';
        });

        content.appendChild(card);
      });
    }

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    
    if (role === 'user') {
      bubble.textContent = text;
    } else {
      bubble.innerHTML = window.marked ? marked.parse(text) : text;
      // Trigger code highlight
      bubble.querySelectorAll('pre code').forEach((block) => {
        if (window.hljs) hljs.highlightElement(block);
      });
    }

    content.appendChild(bubble);

    // If a Word doc was generated, append download card
    if (docxFilename) {
      const downloadCard = document.createElement('div');
      downloadCard.className = 'docx-download-card';
      downloadCard.innerHTML = `
        <div class="docx-info">
          <div class="docx-icon">📘</div>
          <div class="docx-text">
            <h4>${docLabel || 'Dokumen Hasil Review'} Selesai!</h4>
            <span>${docxFilename} (Format Microsoft Word)</span>
          </div>
        </div>
        <a class="btn-download" href="/api/download/${encodeURIComponent(docxFilename)}" download>
          📥 Unduh (.docx)
        </a>
      `;
      content.appendChild(downloadCard);
    }

    row.appendChild(avatar);
    row.appendChild(content);

    chatMessages.appendChild(row);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function createThinkingIndicator() {
    const row = document.createElement('div');
    row.className = 'message-row agent-row';
    row.innerHTML = `
      <div class="avatar agent-avatar">🎓</div>
      <div class="message-content">
        <div class="thinking-indicator">
          <div class="pulse-dot"></div>
          <span>AI Agent sedang membaca dokumen dan menyusun ulasan...</span>
        </div>
      </div>
    `;
    return row;
  }

  // Initial loads
  checkConfig();
  loadTools();
  loadWorkspaceFiles();
});
