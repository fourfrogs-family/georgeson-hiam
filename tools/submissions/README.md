# Submissions (the "Share a photo" page)

`share.html` sends each photo or document to a Google Apps Script web app, which saves the file in a private Drive folder ("Family site submissions"), adds a row to the review sheet inside that folder, and emails a notice. Nothing is published by the script.

`Code.gs` is the script. It lives in Halley's Google account at script.google.com; this copy is the reference.

Setup, once:

1. script.google.com > New project. Replace the sample code with `Code.gs`. Save.
2. Choose the function `setup`, press Run, and approve the permissions. This creates the folder and the review sheet.
3. Deploy > New deployment > type "Web app". Execute as: Me. Who has access: Anyone. Deploy.
4. Copy the web app URL (it ends in `/exec`) into `ENDPOINT` near the bottom of `share.html`.

After editing the script later, use Deploy > Manage deployments > edit > Version: New version, so the URL stays the same.

Limits: 25 MB per file; photos, scans and PDFs only; 80 submissions a day.
