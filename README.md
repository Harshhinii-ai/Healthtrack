# HealthTrack

> The full README (setup, architecture, API docs, decisions) is written in Phase 13.
> This file currently holds the manual test checklist.

## Manual test checklist (frontend)

Run the backend and frontend (see `CLAUDE.md` → Commands), open
**http://localhost:5173**, and work through each row. All data is fictional.

"Automated" shows what a headless-Chrome script verified during development
(scripts were run ad hoc and are not part of this repo). "Manual" is for a
person to tick after trying it by hand.

| # | Area | Steps | Expected result | Automated | Manual |
|---|---|---|---|---|---|
| 1 | Load | Open the app with P-1001 and no data | "No symptoms logged yet…", empty chart message, cards show 0 / – / – | ✅ | ☐ |
| 2 | Validation | Click **Save entry** with an empty description | "Please describe the symptom." Nothing saved | ✅ | ☐ |
| 3 | Validation | Type only spaces, click Save | Same message as #2 | ☐ (backend test only) | ☐ |
| 4 | Validation | Type a description, don't pick a severity, click Save | "Please choose a severity from 1 to 10." | ✅ | ☐ |
| 5 | Submit | Description + severity 4, click Save | "Symptom saved.", form clears, row appears **at the bottom**, cards and chart update | ✅ | ☐ |
| 6 | Order | Add a second entry | Newest entry is the last row | ✅ | ☐ |
| 7 | Persistence | Refresh the page | All entries still shown | ✅ | ☐ |
| 8 | Patients | Switch to P-1002, then back to P-1001 | Each patient sees only their own entries | ✅ | ☐ |
| 9 | Custom ID | Choose "Other patient ID…", enter `P 2001` (with a space) | "Use 1–64 letters, numbers, hyphens or underscores." | ☐ | ☐ |
| 10 | Custom ID | Enter `P-2001`, click Load patient | Empty history for P-2001; entries save to P-2001 | ☐ | ☐ |
| 11 | Chart | Log entries on one day only | One dot + "Only one day logged so far…" | ✅ | ☐ |
| 12 | Chart | Hover a dot | Tooltip with date, average and number of entries | ☐ | ☐ |
| 13 | Network failure | Stop the backend (Ctrl+C), then save | "Not saved: Can't reach the server…", typed text kept, button usable | ✅ | ☐ |
| 14 | Load failure | With the backend stopped, refresh the page | History **and** chart show an error with **Try again** | ✅ | ☐ |
| 15 | Retry | Start the backend, click **Try again** | Data loads, errors disappear | ✅ | ☐ |
| 16 | Server error | (Dev only) make the DB read-only and save | "Not saved: The server ran into a problem…", no technical details shown | ✅ | ☐ |
| 17 | Double submit | Double-click **Save entry** quickly | Exactly one new entry; button shows "Saving…" while busy | ✅ | ☐ |
| 18 | Long text | Paste a 500-character word | Wraps inside the Symptom column; Severity column stays visible | ✅ | ☐ |
| 19 | Injection | Save `<b>hello</b>` | Shown literally as text, not bold | ✅ | ☐ |
| 20 | Keyboard | Use only Tab / Space / arrow keys / Enter to log an entry | Every control reachable with a visible focus outline; arrows change severity; Enter saves | ✅ | ☐ |
| 21 | Keyboard | Focus the patient selector and change patient with the keyboard | Native menu opens; selecting a patient loads their data | ☐ (not automatable headless on macOS) | ☐ |
| 22 | Mobile | Narrow the window to phone width (~375px) | Single column, no sideways scrolling, table readable | ✅ | ☐ |
| 23 | Disclaimer | Look at the chart and footer | "Not a diagnosis" note and footer disclaimer visible | ✅ | ☐ |
