// Admin Auth Gate
const adminLoginScreen = document.getElementById("adminLoginScreen");
const adminDashboardApp = document.getElementById("adminDashboardApp");
const adminLoginForm = document.getElementById("adminLoginForm");
const loginError = document.getElementById("loginError");
const adminLogoutBtn = document.getElementById("adminLogoutBtn");

function checkAdminAuth() {
  const isLoggedIn = sessionStorage.getItem("rumah_admin_auth") === "true";
  adminLoginScreen.style.display = isLoggedIn ? "none" : "grid";
  adminDashboardApp.style.display = isLoggedIn ? "block" : "none";
}

adminLoginForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const user = document.getElementById("adminUser").value.trim();
  const pass = document.getElementById("adminPass").value;
  if (user === "admin" && pass === "rumah2026") {
    sessionStorage.setItem("rumah_admin_auth", "true");
    loginError.style.display = "none";
    checkAdminAuth();
  } else {
    loginError.style.display = "block";
  }
});

adminLogoutBtn.addEventListener("click", () => {
  sessionStorage.removeItem("rumah_admin_auth");
  adminLoginForm.reset();
  checkAdminAuth();
});

checkAdminAuth();

function formatRupiah(num) {
  return "Rp " + Number(num).toLocaleString("id-ID");
}

function updateKPIs() {
  const orders = RuMahDB.getOrders();
  const totalGmv = orders.reduce((sum, o) => sum + o.amount, 0);
  const completedRevenue = orders
    .filter((o) => o.status === "Selesai (Escrow Cair)")
    .reduce((sum, o) => sum + Math.round(o.amount * 0.1), 0);
  const escrowHeld = orders
    .filter((o) => o.status !== "Selesai (Escrow Cair)")
    .reduce((sum, o) => sum + o.amount, 0);

  const completedCount = orders.filter((o) => o.status === "Selesai (Escrow Cair)").length;
  const bepPercent = ((completedCount / 2500) * 100).toFixed(2);

  document.getElementById("kpiGmv").textContent = formatRupiah(totalGmv);
  document.getElementById("kpiTxCount").textContent = `${orders.length} transaksi tercatat`;
  document.getElementById("kpiRevenue").textContent = formatRupiah(completedRevenue);
  document.getElementById("kpiEscrow").textContent = formatRupiah(escrowHeld);
  document.getElementById("kpiBep").textContent = `${bepPercent}%`;
}

function renderOrders() {
  const orders = RuMahDB.getOrders();
  const tbody = document.getElementById("ordersTableBody");

  if (orders.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" style="text-align: center; color: var(--text-muted); padding: 24px;">Belum ada pesanan masuk dari pembeli.</td></tr>`;
    return;
  }

  tbody.innerHTML = orders
    .map((o, idx) => {
      let badgeClass = "status-work";
      if (o.status.includes("Menunggu")) badgeClass = "status-wait";
      if (o.status.includes("Selesai")) badgeClass = "status-done";

      const attachmentInfo = o.attachmentData
        ? `<br><a href="${o.attachmentData}" download="${o.attachmentName}" style="font-size: 0.78rem; color: var(--primary-light); text-decoration: underline;">Lampiran: ${o.attachmentName}</a>`
        : "";

      const resultInfo = o.resultFileName
        ? `<div style="font-size: 0.78rem; color: var(--accent); margin-top: 4px;">Hasil: ${o.resultFileName}</div>`
        : `<div style="margin-top: 4px;"><label style="font-size: 0.75rem; color: var(--text-muted); display:block;">Kirim File Hasil:</label><input type="file" onchange="uploadAdminResult(${idx}, this)" style="font-size: 0.75rem; max-width: 170px;" /></div>`;

      let actionBtn = "";
      if (o.status === "Menunggu Kurasi") {
        actionBtn = `<button class="btn btn-primary btn-sm" onclick="assignWriter(${idx})">Tugaskan Penulis</button>`;
      } else if (o.status === "Sedang Dikerjakan") {
        actionBtn = `<button class="btn btn-outline btn-sm" onclick="markReview(${idx})">Cek Plagiarisme</button>`;
      } else if (o.status === "Menunggu Review Plagiarisme") {
        actionBtn = `<button class="btn btn-accent btn-sm" onclick="releaseEscrow(${idx})">Lolos & Cairkan Escrow</button>`;
      } else {
        actionBtn = `<span style="color: var(--accent); font-weight: 700; font-size: 0.82rem;">✓ Selesai</span>`;
      }

      const priceControl = `
        <div><strong>${formatRupiah(o.amount)}</strong></div>
        ${o.bidPrice ? `<div style="font-size: 0.75rem; color: var(--text-muted);">Tawaran: ${formatRupiah(o.bidPrice)}</div>` : ""}
        <div style="display: flex; gap: 4px; margin-top: 4px;">
          <input type="number" id="fixPrice-${idx}" value="${o.amount}" min="5000" step="5000" style="width: 88px; padding: 3px 6px; font-size: 0.78rem;" />
          <button class="btn btn-outline btn-sm" style="padding: 3px 6px; font-size: 0.75rem;" onclick="setFixedPrice(${idx})">Fix</button>
        </div>
      `;

      return `
        <tr>
          <td><strong>${o.id}</strong></td>
          <td>${o.student}</td>
          <td>${o.task}${attachmentInfo}${resultInfo}</td>
          <td>${o.writer}</td>
          <td>${priceControl}</td>
          <td><span class="status-pill ${badgeClass}">${o.status}</span></td>
          <td>${actionBtn}</td>
        </tr>
      `;
    })
    .join("");
}

window.setFixedPrice = function (idx) {
  const input = document.getElementById(`fixPrice-${idx}`);
  if (!input) return;
  const orders = RuMahDB.getOrders();
  orders[idx].amount = Number(input.value);
  RuMahDB.saveOrders(orders);
  renderOrders();
  updateKPIs();
};

window.uploadAdminResult = async function (idx, inputEl) {
  const file = inputEl.files[0];
  if (!file) return;
  const { fileName, fileData } = await readFileAsDataURL(file);
  const orders = RuMahDB.getOrders();
  orders[idx].resultFileName = fileName;
  orders[idx].resultFileData = fileData;
  orders[idx].status = "Menunggu Review Plagiarisme";
  RuMahDB.saveOrders(orders);
  renderOrders();
  updateKPIs();
};

window.assignWriter = function (idx) {
  const orders = RuMahDB.getOrders();
  const writers = RuMahDB.getWriters().filter((w) => w.status === "Terverifikasi");
  orders[idx].writer = writers.length > 0 ? writers[0].name : "Tim Editor RuMah";
  orders[idx].status = "Sedang Dikerjakan";
  RuMahDB.saveOrders(orders);
  renderOrders();
  updateKPIs();
};

window.markReview = function (idx) {
  const orders = RuMahDB.getOrders();
  orders[idx].status = "Menunggu Review Plagiarisme";
  RuMahDB.saveOrders(orders);
  renderOrders();
  updateKPIs();
};

window.releaseEscrow = function (idx) {
  const orders = RuMahDB.getOrders();
  orders[idx].status = "Selesai (Escrow Cair)";
  RuMahDB.saveOrders(orders);
  renderOrders();
  updateKPIs();
};

function renderWriters() {
  const writers = RuMahDB.getWriters();
  const tbody = document.getElementById("writersTableBody");

  if (writers.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" style="text-align: center; color: var(--text-muted); padding: 24px;">Belum ada pendaftar penulis.</td></tr>`;
    return;
  }

  tbody.innerHTML = writers
    .map((w, idx) => {
      const isVerified = w.status === "Terverifikasi";
      return `
        <tr>
          <td><strong>${w.name}</strong><br><span style="font-size: 0.78rem; color: var(--text-muted);">${w.email || ""}</span></td>
          <td>${w.field}</td>
          <td><span class="status-pill ${isVerified ? "status-done" : "status-wait"}">${w.status}</span></td>
          <td>
            <button class="btn ${isVerified ? "btn-outline" : "btn-accent"} btn-sm" onclick="toggleWriter(${idx})">
              ${isVerified ? "Nonaktifkan" : "Verifikasi Penulis"}
            </button>
          </td>
        </tr>
      `;
    })
    .join("");
}

window.toggleWriter = function (idx) {
  const writers = RuMahDB.getWriters();
  writers[idx].status = writers[idx].status === "Terverifikasi" ? "Menunggu Kurasi" : "Terverifikasi";
  RuMahDB.saveWriters(writers);
  renderWriters();
};

function renderAdminCatalog() {
  const catalog = RuMahDB.getCatalog();
  const listEl = document.getElementById("adminCatalogList");

  if (catalog.length === 0) {
    listEl.innerHTML = `<p style="color: var(--text-muted);">Belum ada file di rak katalog.</p>`;
    return;
  }

  const pending = catalog.filter((c) => !c.approved);
  const published = catalog.filter((c) => c.approved);

  let html = "";
  if (pending.length > 0) {
    html += `<div style="margin-bottom: 18px; padding: 14px; background: #fef3c7; border-radius: 8px;">
      <strong style="color: #b45309;">Menunggu Konfirmasi Harga & Persetujuan Admin:</strong>
      <ul style="margin-top: 8px; padding-left: 18px;">
        ${pending
          .map(
            (c) => `
          <li style="margin-bottom: 8px;">
            [${c.category}] <strong>${c.title}</strong> (oleh: ${c.proposedBy}) — Usulan: ${formatRupiah(c.price)}
            <input type="number" id="approvePrice-${c.id}" value="${c.price}" min="5000" step="5000" style="width: 110px; padding: 4px 6px; margin-left: 8px;" />
            <button class="btn btn-accent btn-sm" style="margin-left: 6px;" onclick="approveCatalog(${c.id})">Setujui & Terbitkan</button>
            <button class="btn btn-outline btn-sm" style="margin-left: 4px;" onclick="deleteCatalogById(${c.id})">Tolak</button>
          </li>
        `
          )
          .join("")}
      </ul>
    </div>`;
  }

  html += `<strong>Rak Katalog Aktif (Tampil di Pembeli):</strong>`;
  if (published.length === 0) {
    html += `<p style="color: var(--text-muted); margin-top: 6px;">Belum ada file yang diterbitkan.</p>`;
  } else {
    html += `<ul style="margin-top: 8px; padding-left: 18px;">
      ${published
        .map(
          (c) =>
            `<li style="margin-bottom: 6px;">[${c.category}] <strong>${c.title}</strong> (${c.field}) — <strong>${formatRupiah(c.price)}</strong> <span style="font-size:0.8rem; color:var(--text-muted);">(${c.fileName || "Tanpa file"})</span> <button class="btn btn-outline btn-sm" style="margin-left: 8px; padding: 2px 8px;" onclick="deleteCatalogById(${c.id})">Hapus</button></li>`
        )
        .join("")}
    </ul>`;
  }

  listEl.innerHTML = html;
}

window.approveCatalog = function (id) {
  const catalog = RuMahDB.getCatalog();
  const item = catalog.find((c) => c.id === id);
  if (!item) return;
  const priceInput = document.getElementById(`approvePrice-${id}`);
  if (priceInput) item.price = Number(priceInput.value);
  item.approved = true;
  RuMahDB.saveCatalog(catalog);
  renderAdminCatalog();
};

window.deleteCatalogById = function (id) {
  const catalog = RuMahDB.getCatalog().filter((c) => c.id !== id);
  RuMahDB.saveCatalog(catalog);
  renderAdminCatalog();
};

document.getElementById("addCatalogForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = document.getElementById("catFile").files[0];
  const { fileName, fileData } = await readFileAsDataURL(file);

  RuMahDB.addCatalogItem({
    title: document.getElementById("catTitle").value.trim(),
    category: document.getElementById("catType").value,
    field: document.getElementById("catField").value.trim(),
    price: Number(document.getElementById("catPrice").value),
    desc: document.getElementById("catDesc").value.trim(),
    fileName,
    fileData,
    proposedBy: "Admin",
    approved: true
  });
  e.target.reset();
  renderAdminCatalog();
});

window.addEventListener("storage", () => {
  updateKPIs();
  renderOrders();
  renderWriters();
  renderAdminCatalog();
});

updateKPIs();
renderOrders();
renderWriters();
renderAdminCatalog();
