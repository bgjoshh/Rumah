const catalogGrid = document.getElementById("catalogGrid");
const searchInput = document.getElementById("searchInput");
const filterTabs = document.getElementById("filterTabs");

let activeCategory = "Semua";

function formatRupiah(num) {
  return "Rp " + Number(num).toLocaleString("id-ID");
}

function renderCatalog() {
  const catalogItems = RuMahDB.getCatalog().filter((item) => item.approved === true);
  const query = searchInput.value.trim().toLowerCase();
  const filtered = catalogItems.filter((item) => {
    const matchCat = activeCategory === "Semua" || item.category === activeCategory;
    const matchQuery =
      item.title.toLowerCase().includes(query) ||
      item.field.toLowerCase().includes(query) ||
      item.category.toLowerCase().includes(query);
    return matchCat && matchQuery;
  });

  if (catalogItems.length === 0) {
    catalogGrid.innerHTML = `<p style="grid-column: 1 / -1; text-align: center; color: var(--text-muted);">Belum ada file tugas di rak katalog. Admin atau penulis terverifikasi dapat menambahkannya.</p>`;
    return;
  }

  if (filtered.length === 0) {
    catalogGrid.innerHTML = `<p style="grid-column: 1 / -1; text-align: center; color: var(--text-muted);">Tidak ada file tugas yang sesuai dengan pencarian Anda.</p>`;
    return;
  }

  catalogGrid.innerHTML = filtered
    .map(
      (item) => `
      <div class="card product-card">
        <div>
          <div class="product-meta">
            <span class="badge">${item.category}</span>
            <span class="badge badge-green">${item.fileName ? "Siap Unduh" : "Dokumen"}</span>
          </div>
          <h3 style="margin-top: 12px;">${item.title}</h3>
          <p style="font-size: 0.84rem; color: var(--primary-light); font-weight: 600; margin-bottom: 6px;">${item.field}</p>
          <p>${item.desc}</p>
        </div>
        <div class="product-footer">
          <span class="price" style="color: var(--accent);">Gratis</span>
          <button class="btn btn-primary" onclick="openCatalogPayment(${item.id})">Download</button>
        </div>
      </div>
    `
    )
    .join("");
}

filterTabs.addEventListener("click", (e) => {
  if (!e.target.classList.contains("filter-btn")) return;
  document.querySelectorAll(".filter-btn").forEach((btn) => btn.classList.remove("active"));
  e.target.classList.add("active");
  activeCategory = e.target.dataset.category;
  renderCatalog();
});

searchInput.addEventListener("input", renderCatalog);

window.openCatalogPayment = function (itemId) {
  const item = RuMahDB.getCatalog().find((c) => c.id === itemId);
  if (!item) return;

  openModal(
    "Download File Gratis",
    `
      <div style="background: var(--surface-alt); padding: 14px; border-radius: 8px; margin-bottom: 14px;">
        <span class="badge" style="margin-bottom: 6px; display: inline-block;">${item.category}</span>
        <strong style="display: block; margin-bottom: 4px;">${item.title}</strong>
        <p style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 8px;">${item.desc}</p>
        <span style="color: var(--accent); font-weight: 800; font-size: 1.15rem;">Gratis (Versi 1)</span>
      </div>
      <button class="btn btn-accent" style="width: 100%;" onclick="confirmCatalogDownload(${item.id})">Download File Sekarang</button>
    `
  );
};

window.confirmCatalogDownload = function (itemId) {
  const item = RuMahDB.getCatalog().find((c) => c.id === itemId);
  if (!item) return;

  RuMahDB.addOrder({
    student: "Pembeli Katalog",
    email: "-",
    task: `[Download Katalog] ${item.title}`,
    field: item.field,
    format: "File Siap Pakai",
    notes: "Pembelian langsung dari rak katalog",
    amount: 0,
    status: "Selesai (Gratis)"
  });

  const downloadBtn = item.fileData
    ? `<a href="${item.fileData}" download="${item.fileName || "dokumen-rumah"}" class="btn btn-primary" style="width: 100%; margin-bottom: 8px;">Unduh File (${item.fileName})</a>`
    : `<p style="font-size: 0.85rem; color: var(--warning); margin-bottom: 10px;">File demo belum dilampirkan oleh admin.</p>`;

  modalBody.innerHTML = `
    <div style="text-align: center; padding: 10px 0;">
      <div style="width: 48px; height: 48px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); display: grid; place-items: center; font-weight: 800; font-size: 1.3rem; margin: 0 auto 12px;">✓</div>
      <h4 style="margin-bottom: 8px;">Pembayaran Berhasil!</h4>
      ${downloadBtn}
      <button class="btn btn-outline" style="width: 100%;" onclick="closeModal()">Tutup</button>
    </div>
  `;
};

// Modal Logic
const modalBackdrop = document.getElementById("modalBackdrop");
const modalTitle = document.getElementById("modalTitle");
const modalBody = document.getElementById("modalBody");
const closeModalBtn = document.getElementById("closeModalBtn");

function openModal(title, html) {
  modalTitle.textContent = title;
  modalBody.innerHTML = html;
  modalBackdrop.classList.add("open");
}

function closeModal() {
  modalBackdrop.classList.remove("open");
}

closeModalBtn.addEventListener("click", closeModal);
modalBackdrop.addEventListener("click", (e) => {
  if (e.target === modalBackdrop) closeModal();
});

// Writer Daftar & Login Modal
document.getElementById("openWriterBtn").addEventListener("click", () => {
  showWriterModal("login");
});

window.showWriterModal = function (tab) {
  const isLogin = tab === "login";
  openModal(
    "Portal Penulis RuMah",
    `
      <div style="display: flex; gap: 8px; margin-bottom: 16px;">
        <button class="btn ${isLogin ? "btn-primary" : "btn-outline"}" style="flex: 1;" onclick="showWriterModal('login')">Login Penulis</button>
        <button class="btn ${!isLogin ? "btn-primary" : "btn-outline"}" style="flex: 1;" onclick="showWriterModal('register')">Daftar Baru</button>
      </div>
      ${
        isLogin
          ? `
          <form id="writerLoginForm" style="display: grid; gap: 12px;">
            <input type="email" id="wLoginEmail" class="form-control" placeholder="Email Terdaftar" required />
            <input type="password" id="wLoginPass" class="form-control" placeholder="Password" required />
            <p id="wLoginErr" style="color: #dc2626; font-size: 0.84rem; display: none;"></p>
            <button type="submit" class="btn btn-primary">Masuk sebagai Penulis</button>
          </form>
        `
          : `
          <form id="writerRegForm" style="display: grid; gap: 12px;">
            <input type="text" id="writerName" class="form-control" placeholder="Nama Lengkap" required />
            <input type="email" id="writerEmail" class="form-control" placeholder="Email Aktif" required />
            <input type="password" id="writerPass" class="form-control" placeholder="Buat Password" required />
            <input type="text" id="writerField" class="form-control" placeholder="Keahlian (misal: Ekonomi, IT)" required />
            <button type="submit" class="btn btn-accent">Kirim Pendaftaran</button>
          </form>
        `
      }
    `
  );

  if (isLogin) {
    document.getElementById("writerLoginForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const email = document.getElementById("wLoginEmail").value.trim();
      const pass = document.getElementById("wLoginPass").value;
      const errEl = document.getElementById("wLoginErr");
      const writer = RuMahDB.getWriters().find((w) => w.email === email && w.password === pass);

      if (!writer) {
        errEl.textContent = "Email atau password salah.";
        errEl.style.display = "block";
        return;
      }
      if (writer.status !== "Terverifikasi") {
        errEl.textContent = "Akun Anda masih menunggu verifikasi Admin.";
        errEl.style.display = "block";
        return;
      }
      sessionStorage.setItem("rumah_writer_auth", JSON.stringify(writer));
      window.location.href = "writer.html";
    });
  } else {
    document.getElementById("writerRegForm").addEventListener("submit", (e) => {
      e.preventDefault();
      RuMahDB.addWriter({
        name: document.getElementById("writerName").value.trim(),
        email: document.getElementById("writerEmail").value.trim(),
        password: document.getElementById("writerPass").value,
        field: document.getElementById("writerField").value.trim()
      });
      modalBody.innerHTML = `
        <p style="color: var(--accent); font-weight: 700; text-align: center; padding: 16px 0;">
          Pendaftaran berhasil! Silakan tunggu konfirmasi Admin sebelum login sebagai penulis.
        </p>
      `;
    });
  }
};

// AI Joki Modal (CBR / CJR)
const openAiJokiBtn = document.getElementById("openAiJokiBtn");
if (openAiJokiBtn) {
  openAiJokiBtn.addEventListener("click", () => {
    openModal(
      "Kerjakan Otomatis (CBR / CJR)",
      `
        <form id="aiJokiForm" style="display: grid; gap: 12px;">
          <div class="form-group">
            <label>Pilih Jenis Tugas</label>
            <div style="display: flex; gap: 10px;">
              <label style="flex:1; display:flex; align-items:center; gap:6px; padding:10px; border:1px solid var(--border); border-radius:8px; cursor:pointer;">
                <input type="radio" name="jokiType" value="CBR" checked /> <strong>CBR</strong> (Buku)
              </label>
              <label style="flex:1; display:flex; align-items:center; gap:6px; padding:10px; border:1px solid var(--border); border-radius:8px; cursor:pointer;">
                <input type="radio" name="jokiType" value="CJR" /> <strong>CJR</strong> (Jurnal)
              </label>
            </div>
          </div>
          <div class="form-group">
            <label for="jokiNama">Nama Mahasiswa (Opsional)</label>
            <input type="text" id="jokiNama" class="form-control" placeholder="Untuk identitas di cover/dokumen" />
          </div>
          <div class="form-group">
            <label for="jokiFile1">Upload File Jurnal / Buku 1 (Wajib)</label>
            <input type="file" id="jokiFile1" class="form-control" accept=".pdf,.docx,.txt" required />
          </div>
          <div class="form-group">
            <label for="jokiFile2">Upload File Jurnal / Buku 2 (Opsional)</label>
            <input type="file" id="jokiFile2" class="form-control" accept=".pdf,.docx,.txt" />
          </div>
          <div id="aiJokiStatus" style="font-size: 0.86rem; color: var(--text-muted);"></div>
          <button type="submit" id="aiJokiSubmitBtn" class="btn btn-accent">Kirim ke Admin</button>
        </form>
      `
    );

    document.getElementById("aiJokiForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const file1 = document.getElementById("jokiFile1").files[0];
      const file2 = document.getElementById("jokiFile2").files[0];
      const nama = document.getElementById("jokiNama").value.trim();
      const statusEl = document.getElementById("aiJokiStatus");
      const submitBtn = document.getElementById("aiJokiSubmitBtn");

      const formData = new FormData();
      formData.append("provider", "gemini");
      formData.append("files", file1);
      if (file2) formData.append("files", file2);
      if (nama) formData.append("nama", nama);

      submitBtn.disabled = true;
      submitBtn.textContent = "Sedang diproses Admin...";
      statusEl.textContent = "Mengirim file ke Admin dan menyusun dokumen, mohon tunggu...";

      try {
        const res = await fetch("http://127.0.0.1:8000/api/upload-and-review", {
          method: "POST",
          body: formData
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Gagal memproses dokumen.");

        const downloadUrl = data.download_url
          ? (data.download_url.startsWith("http") ? data.download_url : `http://127.0.0.1:8000${data.download_url}`)
          : `http://127.0.0.1:8000/api/download/${encodeURIComponent(data.docx_filename)}`;

        modalBody.innerHTML = `
          <div style="text-align: center; padding: 12px 0;">
            <div style="width: 48px; height: 48px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); display: grid; place-items: center; font-weight: 800; font-size: 1.3rem; margin: 0 auto 12px;">✓</div>
            <h4 style="margin-bottom: 6px;">Tugas Selesai Diproses!</h4>
            <p style="font-size: 0.9rem; color: var(--text-muted); margin-bottom: 16px;">
              Dokumen hasil sudah siap diunduh dalam format Word (.docx).
            </p>
            <a href="${downloadUrl}" download class="btn btn-primary" style="width: 100%; margin-bottom: 8px;">Download Hasil (.docx)</a>
            <button class="btn btn-outline" style="width: 100%;" onclick="closeModal()">Tutup</button>
          </div>
        `;
      } catch (err) {
        statusEl.style.color = "#dc2626";
        statusEl.textContent = "Error: " + err.message + " (Pastikan server AI Joki di port 8000 sedang berjalan)";
        submitBtn.disabled = false;
        submitBtn.textContent = "Kirim ke Admin";
      }
    });
  });
}

// FAQ Accordion
document.querySelectorAll(".faq-q").forEach((btn) => {
  btn.addEventListener("click", () => {
    btn.parentElement.classList.toggle("open");
  });
});

window.addEventListener("storage", (e) => {
  if (e.key === DB_KEYS.CATALOG) renderCatalog();
});

renderCatalog();
