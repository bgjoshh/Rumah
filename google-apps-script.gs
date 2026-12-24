// Salin seluruh kode ini ke Extensions -> Apps Script di Google Sheets Anda,
// lalu klik Deploy -> New deployment -> Web app (Execute as: Me, Who has access: Anyone).

const FOLDER_NAME = "RuMah_Files";

function getOrCreateFolder() {
  const folders = DriveApp.getFoldersByName(FOLDER_NAME);
  if (folders.hasNext()) return folders.next();
  return DriveApp.createFolder(FOLDER_NAME);
}

function getOrCreateSheet(name, headers) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(name);
  if (!sheet) {
    sheet = ss.insertSheet(name);
    sheet.appendRow(headers);
  }
  return sheet;
}

function saveBase64ToDrive(fileName, base64Data) {
  if (!base64Data || !base64Data.includes(",")) return "";
  const parts = base64Data.split(",");
  const mimeMatch = parts[0].match(/:(.*?);/);
  const mimeType = mimeMatch ? mimeMatch[1] : "application/octet-stream";
  const bytes = Utilities.base64Decode(parts[1]);
  const blob = Utilities.newBlob(bytes, mimeType, fileName || "dokumen");
  const folder = getOrCreateFolder();
  const file = folder.createFile(blob);
  file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
  return file.getDownloadUrl();
}

function doGet(e) {
  const ordersSheet = getOrCreateSheet("Orders", ["id", "student", "email", "task", "field", "amount", "status", "writer", "fileUrl", "createdAt"]);
  const writersSheet = getOrCreateSheet("Writers", ["id", "name", "email", "password", "field", "status", "createdAt"]);
  const catalogSheet = getOrCreateSheet("Catalog", ["id", "title", "category", "field", "price", "desc", "fileName", "fileUrl", "proposedBy", "approved"]);

  const toObjects = (sheet) => {
    const data = sheet.getDataRange().getValues();
    if (data.length < 2) return [];
    const headers = data[0];
    return data.slice(1).map((row) => {
      const obj = {};
      headers.forEach((h, i) => (obj[h] = row[i]));
      return obj;
    });
  };

  const result = {
    orders: toObjects(ordersSheet),
    writers: toObjects(writersSheet),
    catalog: toObjects(catalogSheet)
  };

  return ContentService.createTextOutput(JSON.stringify(result)).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  const body = JSON.parse(e.postData.contents);
  const action = body.action;
  const data = body.data || {};

  if (action === "addOrder") {
    const sheet = getOrCreateSheet("Orders", ["id", "student", "email", "task", "field", "amount", "status", "writer", "fileUrl", "createdAt"]);
    const fileUrl = saveBase64ToDrive(data.attachmentName, data.attachmentData);
    sheet.appendRow([data.id, data.student, data.email, data.task, data.field, data.amount, data.status, data.writer, fileUrl, data.createdAt]);
  } else if (action === "addWriter") {
    const sheet = getOrCreateSheet("Writers", ["id", "name", "email", "password", "field", "status", "createdAt"]);
    sheet.appendRow([data.id, data.name, data.email, data.password, data.field, data.status, data.createdAt]);
  } else if (action === "addCatalog") {
    const sheet = getOrCreateSheet("Catalog", ["id", "title", "category", "field", "price", "desc", "fileName", "fileUrl", "proposedBy", "approved"]);
    const fileUrl = saveBase64ToDrive(data.fileName, data.fileData);
    sheet.appendRow([data.id, data.title, data.category, data.field, data.price, data.desc, data.fileName, fileUrl, data.proposedBy, data.approved]);
  }

  return ContentService.createTextOutput(JSON.stringify({ status: "ok" })).setMimeType(ContentService.MimeType.JSON);
}
