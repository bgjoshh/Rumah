// Shared Client-Side Database (localStorage + Google Sheets & Drive Sync)
// Tempelkan URL Web App dari Google Apps Script di bawah ini:
const GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzgrsle1FmI0UEFZSXd8YFeN1gtpRnB41vgdGpeUeH3kIdUBg_Yu_Z3d5iVMlhAVp46/exec";

const DB_KEYS = {
  ORDERS: "rumah_db_orders",
  WRITERS: "rumah_db_writers",
  CATALOG: "rumah_db_catalog"
};

const RuMahDB = {
  // --- ORDERS ---
  getOrders() {
    return JSON.parse(localStorage.getItem(DB_KEYS.ORDERS) || "[]");
  },
  saveOrders(orders) {
    localStorage.setItem(DB_KEYS.ORDERS, JSON.stringify(orders));
  },
  addOrder(order) {
    const orders = this.getOrders();
    const nextNum = orders.length + 101;
    const newOrder = {
      id: `RM-${nextNum}`,
      writer: "Belum Ditugaskan",
      status: "Menunggu Kurasi",
      resultFileName: "",
      resultFileData: "",
      createdAt: new Date().toISOString(),
      ...order
    };
    orders.unshift(newOrder);
    this.saveOrders(orders);
    syncToGoogleSheet("addOrder", newOrder);
    return newOrder;
  },

  // --- WRITERS ---
  getWriters() {
    return JSON.parse(localStorage.getItem(DB_KEYS.WRITERS) || "[]");
  },
  saveWriters(writers) {
    localStorage.setItem(DB_KEYS.WRITERS, JSON.stringify(writers));
  },
  addWriter(writer) {
    const writers = this.getWriters();
    const newWriter = {
      id: Date.now(),
      status: "Menunggu Kurasi",
      createdAt: new Date().toISOString(),
      ...writer
    };
    writers.unshift(newWriter);
    this.saveWriters(writers);
    syncToGoogleSheet("addWriter", newWriter);
    return newWriter;
  },

  // --- CATALOG (Downloadable Files) ---
  getCatalog() {
    return JSON.parse(localStorage.getItem(DB_KEYS.CATALOG) || "[]");
  },
  saveCatalog(catalog) {
    localStorage.setItem(DB_KEYS.CATALOG, JSON.stringify(catalog));
  },
  addCatalogItem(item) {
    const catalog = this.getCatalog();
    const newItem = {
      id: Date.now(),
      approved: false,
      proposedBy: "Admin",
      fileName: "",
      fileData: "",
      desc: "Referensi akademik terstandarisasi dari tim RuMah.",
      ...item
    };
    catalog.unshift(newItem);
    this.saveCatalog(catalog);
    syncToGoogleSheet("addCatalog", newItem);
    return newItem;
  }
};

// Helper to read uploaded file as DataURL (for local demo download)
function readFileAsDataURL(file) {
  return new Promise((resolve, reject) => {
    if (!file) return resolve({ fileName: "", fileData: "" });
    const reader = new FileReader();
    reader.onload = () => resolve({ fileName: file.name, fileData: reader.result });
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function syncToGoogleSheet(action, data) {
  if (!GOOGLE_SCRIPT_URL) return;
  fetch(GOOGLE_SCRIPT_URL, {
    method: "POST",
    mode: "no-cors",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action, data })
  }).catch((err) => console.error("Google Sheet sync error:", err));
}
