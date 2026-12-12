# Sync setup (one time, ~10 minutes)

The app saves everything on the phone first. This step makes both phones save
to one Google Sheet, so you see each other's logs and nothing is lost if a
phone's browser data is cleared.

1. **Create the sheet.** In Google Drive, make a new Google Sheet, e.g. "Climb Log".
2. **Add the script.** In the sheet: *Extensions → Apps Script*. Delete what's
   there, paste all of `Code.gs` from this folder, and click **Save**.
3. **Set a passcode.** In the Apps Script editor: *Project Settings* (gear icon)
   → *Script Properties* → **Add script property**:
   `PASSCODE` = any word you both know. (The app's address is public; the
   passcode stops anyone else writing to your sheet.)
4. **Deploy.** *Deploy → New deployment* → type **Web app**.
   - Execute as: **Me**
   - Who has access: **Anyone**
   - Click **Deploy**, approve the Google permissions prompt (it warns because
     the script is yours and unverified: *Advanced → Go to … (unsafe)*).
   - Copy the **Web app URL** (ends in `/exec`).
5. **On each phone:** open the app → ⚙︎ → paste the URL and the passcode →
   **Save**. The status line under the date should read **Synced ✓**.

The script creates two tabs on first save: **Log** (one row per exercise, or
per set for loaded exercises) and **Checkins** (fingers / back / fatigue).

**If you edit `Code.gs` later:** *Deploy → Manage deployments → ✏️ → Version:
New version → Deploy*. The URL stays the same.
