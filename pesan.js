const orderType = document.getElementById("orderType");
const orderBidPrice = document.getElementById("orderBidPrice");
const estimatedPriceEl = document.getElementById("estimatedPrice");
const customOrderForm = document.getElementById("customOrderForm");

const modalBackdrop = document.getElementById("modalBackdrop");
const modalTitle = document.getElementById("modalTitle");
const modalBody = document.getElementById("modalBody");
const closeModalBtn = document.getElementById("closeModalBtn");

function formatRupiah(num) {
  return "Rp " + Number(num).toLocaleString("id-ID");
}

function updateBidDisplay() {
  const bid = Number(orderBidPrice.value) || 0;
  estimatedPriceEl.textContent = formatRupiah(bid);
}

orderType.addEventListener("change", () => {
  orderBidPrice.value = orderType.value;
  updateBidDisplay();
});
orderBidPrice.addEventListener("input", updateBidDisplay);

let pendingOrder = null;

customOrderForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const name = document.getElementById("orderName").value.trim();
  const email = document.getElementById("orderEmail").value.trim();
  const typeLabel = orderType.options[orderType.selectedIndex].text;
  const field = document.getElementById("orderField").value.trim();
  const format = document.getElementById("orderFormat").value;
  const notes = document.getElementById("orderNotes").value.trim();
  const bidPrice = Number(orderBidPrice.value);
  const fileObj = document.getElementById("orderFile").files[0];
  const { fileName, fileData } = await readFileAsDataURL(fileObj);

  pendingOrder = {
    student: name,
    email,
    task: `${typeLabel} — ${field}`,
    field,
    format,
    notes,
    attachmentName: fileName,
    attachmentData: fileData,
    bidPrice,
    amount: bidPrice
  };

  modalTitle.textContent = "Konfirmasi Pesanan & Tawaran";
  modalBody.innerHTML = `
    <p style="color: var(--text-muted); margin-bottom: 14px;">Detail pesanan Anda:</p>
    <div style="background: var(--surface-alt); padding: 14px; border-radius: 8px; margin-bottom: 16px;">
      <strong style="display: block; margin-bottom: 4px;">${pendingOrder.task}</strong>
      ${fileName ? `<span style="font-size: 0.82rem; color: var(--text-muted); display: block; margin-bottom: 6px;">Lampiran: ${fileName}</span>` : ""}
      <span style="color: var(--primary); font-weight: 800; font-size: 1.15rem;">Tawaran: ${formatRupiah(bidPrice)}</span>
    </div>
    <p style="font-size: 0.88rem; color: var(--text-muted); margin-bottom: 18px;">
      Admin akan meninjau pesanan dan memberikan <strong>harga fix</strong> sebelum dikerjakan.
    </p>
    <button class="btn btn-accent" style="width: 100%;" onclick="confirmCustomOrder()">Kirim ke Admin RuMah</button>
  `;
  modalBackdrop.classList.add("open");
});

window.confirmCustomOrder = function () {
  if (!pendingOrder) return;
  const saved = RuMahDB.addOrder(pendingOrder);
  pendingOrder = null;
  customOrderForm.reset();
  updateBidDisplay();

  modalBody.innerHTML = `
    <div style="text-align: center; padding: 12px 0;">
      <div style="width: 48px; height: 48px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); display: grid; place-items: center; font-weight: 800; font-size: 1.3rem; margin: 0 auto 12px;">✓</div>
      <h4 style="margin-bottom: 6px;">Pesanan ${saved.id} Terkirim!</h4>
      <p style="font-size: 0.9rem; color: var(--text-muted); margin-bottom: 16px;">
        Pesanan Anda sudah masuk ke Admin RuMah. Anda juga bisa langsung mengerjakannya sekarang menggunakan AI Joki.
      </p>
      <div style="display: grid; gap: 8px;">
        <a href="http://localhost:8000" target="_blank" class="btn btn-accent">Kerjakan Langsung di AI Joki</a>
        <a href="index.html" class="btn btn-outline">Kembali ke Beranda</a>
      </div>
    </div>
  `;
};

closeModalBtn.addEventListener("click", () => modalBackdrop.classList.remove("open"));
modalBackdrop.addEventListener("click", (e) => {
  if (e.target === modalBackdrop) modalBackdrop.classList.remove("open");
});

updateBidDisplay();
