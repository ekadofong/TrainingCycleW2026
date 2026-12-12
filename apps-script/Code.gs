/**
 * Climb Log sync backend — paste into Extensions → Apps Script of the log Google Sheet.
 * Setup: see apps-script/SETUP.md.
 *
 * Sheets (created automatically):
 *   Log       one row per exercise (or per set for loaded exercises)
 *   Checkins  one row per climber per day: fingers / back / fatigue (0–10)
 *
 * Saving a day replaces that climber's rows for that date, so edits never duplicate.
 */

const LOG_HEADERS = ["updated_at", "climber", "date", "week", "day", "block", "exercise", "item_key",
                     "set", "done", "load", "rpe", "note", "item_done"];
const CI_HEADERS = ["updated_at", "climber", "date", "week", "day", "fingers", "back", "fatigue"];

function sheet_(name, headers) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.appendRow(headers);
    sh.setFrozenRows(1);
    sh.getRange("C:C").setNumberFormat("@"); // keep dates as text (YYYY-MM-DD)
  }
  return sh;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function checkPass_(p) {
  const want = PropertiesService.getScriptProperties().getProperty("PASSCODE");
  if (!want) throw new Error("PASSCODE script property not set");
  if (p !== want) throw new Error("wrong passcode");
}

function deleteRows_(sh, climber, date) {
  const n = sh.getLastRow();
  if (n < 2) return;
  const vals = sh.getRange(2, 2, n - 1, 2).getDisplayValues(); // climber, date
  for (let i = vals.length - 1; i >= 0; i--) {
    if (vals[i][0] === climber && vals[i][1] === date) sh.deleteRow(i + 2);
  }
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    const body = JSON.parse(e.postData.contents);
    checkPass_(body.pass);
    if (body.action !== "saveDay") throw new Error("unknown action");
    if (!/^\d{4}-\d{2}-\d{2}$/.test(body.date)) throw new Error("bad date");
    lock.waitLock(20000);
    const now = new Date();
    const log = sheet_("Log", LOG_HEADERS);
    deleteRows_(log, body.climber, body.date);
    const rows = (body.rows || []).map(r => [now, body.climber, body.date, body.week, body.day, r.block,
      r.exercise, r.item_key, r.set, r.done, r.load, r.rpe, r.note, r.item_done]);
    if (rows.length) log.getRange(log.getLastRow() + 1, 1, rows.length, LOG_HEADERS.length).setValues(rows);

    const ci = sheet_("Checkins", CI_HEADERS);
    deleteRows_(ci, body.climber, body.date);
    const c = body.checkin || {};
    if (["fingers", "back", "fatigue"].some(k => c[k] !== undefined && c[k] !== "")) {
      ci.appendRow([now, body.climber, body.date, body.week, body.day, c.fingers ?? "", c.back ?? "", c.fatigue ?? ""]);
    }
    return json_({ ok: true, saved: rows.length });
  } catch (err) {
    return json_({ ok: false, error: String(err.message || err) });
  } finally {
    try { lock.releaseLock(); } catch (_) {}
  }
}

function doGet(e) {
  try {
    checkPass_(e.parameter.pass);
    if (e.parameter.action !== "all") throw new Error("unknown action");
    const climber = e.parameter.climber;
    const read = (name, headers) => {
      const sh = sheet_(name, headers);
      const n = sh.getLastRow();
      if (n < 2) return [];
      return sh.getRange(2, 1, n - 1, headers.length).getDisplayValues()
        .filter(r => r[1] === climber)
        .map(r => Object.fromEntries(headers.map((h, i) => [h, r[i]])));
    };
    return json_({ ok: true, rows: read("Log", LOG_HEADERS), checkins: read("Checkins", CI_HEADERS) });
  } catch (err) {
    return json_({ ok: false, error: String(err.message || err) });
  }
}
