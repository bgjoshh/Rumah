const writerAuthRaw = sessionStorage.getItem("rumah_writer_auth");
if (!writerAuthRaw) {
  window.location.href = "index.html";
}
const currentWriter = JSON.parse(writerAuthRaw || "{}");
document.getElementById("writerGreeting").textContent = `Halo, ${currentWriter.name || "Penulis"}`;

document.getElementById("writerLogoutBtn").addEventListener("click", () => {
  sessionStorage.removeItem("rumah_writer_auth");
  window.location.href = "index.html";
});

function renderWriterOrders() {
  const orders = RuMahDB.getOrders().filter(
    (o) => o.writer === currentWriter.name || o.status === "Sedang Dikerjakan"
  );
  const tbody = document.getElementById("writerOrdersBody");

  if (orders.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="text-align: center; color: var(--text-muted); padding: 20px;">Belum ada tugas yang ditugaskan kepada Anda.</td></tr>`;
    return;
  }

  tbody.innerHTML = orders
    .map(
      (o) => `
      <tr>
        <td><strong>${o.id}</strong></td>
        <td>${o.task}</td>
        <td>
          <div style="font-size: 0.84rem;">${o.notes || "-"}</div>
          ${
            o.attachmentData
              ? `<a href="${o.attachmentData}" download="${o.attachmentName}" style="font-size: 0.8rem; color: var(--primary-light); text-decoration: underline;">Unduh Soal: ${o.attachmentName}</a>`
              : ""
          }
        </td>
        <td><strong>${o.status}</strong></td>
        <td>
          ${
            o.resultFileName
              ? `<span style="color: var(--accent); font-weight: 700; font-size: 0.82rem;">✓ Terkirim (${o.resultFileName})</span>`
              : `<input type="file" onchange="submitOrderResult('${o.id}', this)" style="font-size: 0.8rem; max-width: 190px;" />`
          }
        </td>
      </tr>
    `
    )
    .join("");
}

window.submitOrderResult = async function (orderId, inputEl) {
  const file = inputEl.files[0];
  if (!file) return;
  const { fileName, fileData } = await readFileAsDataURL(file);
  const orders = RuMahDB.getOrders();
  const target = orders.find((o) => o.id === orderId);
  if (target) {
    target.resultFileName = fileName;
    target.resultFileData = fileData;
    target.status = "Menunggu Review Plagiarisme";
    RuMahDB.saveOrders(orders);
    renderWriterOrders();
  }
};

document.getElementById("writerCatalogForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const file = document.getElementById("wcFile").files[0];
  const { fileName, fileData } = await readFileAsDataURL(file);

  RuMahDB.addCatalogItem({
    title: document.getElementById("wcTitle").value.trim(),
    category: document.getElementById("wcCategory").value,
    field: document.getElementById("wcField").value.trim(),
    price: Number(document.getElementById("wcPrice").value),
    desc: document.getElementById("wcDesc").value.trim(),
    fileName,
    fileData,
    proposedBy: currentWriter.name,
    approved: false
  });

  e.target.reset();
  document.getElementById("writerCatalogStatus").textContent =
    "✓ File berhasil diajukan! Menunggu konfirmasi harga & persetujuan Admin.";
  renderWriterCatalog();
});

function renderWriterCatalog() {
  const listEl = document.getElementById("writerCatalogList");
  const myItems = RuMahDB.getCatalog().filter((c) => c.proposedBy === currentWriter.name);
  if (myItems.length === 0) {
    listEl.innerHTML = `<p style="color: var(--text-muted);">Belum ada file katalog yang Anda ajukan.</p>`;
    return;
  }
  listEl.innerHTML =
    "<strong>Status Pengajuan File Katalog Anda:</strong><ul style='margin-top: 8px; padding-left: 18px;'>" +
    myItems
      .map(
        (c) =>
          `<li style="margin-bottom: 6px;">[${c.category}] <strong>${c.title}</strong> — Rp ${Number(c.price).toLocaleString("id-ID")} <span style="margin-left: 6px; font-weight: 700; color: ${c.approved ? "var(--accent)" : "var(--warning)"};">(${c.approved ? "✓ Diterbitkan Admin" : "Menunggu Konfirmasi Admin"})</span></li>`
      )
      .join("") +
    "</ul>";
}

window.addEventListener("storage", () => {
  renderWriterOrders();
  renderWriterCatalog();
});
renderWriterOrders();
renderWriterCatalog();
