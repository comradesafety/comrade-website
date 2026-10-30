/**
 * WaitlistCode.gs
 * Standalone Google Apps Script Web App for Comrade's Early-Access Waitlist.
 *
 * Appends waitlist submissions directly to a "Waitlist" tab in Google Sheets
 * and optionally sends confirmation and alert emails.
 *
 * ============================================================================
 * QUICK SETUP INSTRUCTIONS:
 * ============================================================================
 * 1. Open Google Sheets (https://sheets.google.com) and create a new spreadsheet
 *    titled "Comrade Waitlist" (or open an existing spreadsheet).
 * 2. In Google Sheets, click: Extensions > Apps Script.
 * 3. Delete any default code in the editor and paste the ENTIRE contents of this file.
 * 4. (Optional) Adjust CONFIG below if needed (e.g. notification email).
 * 5. Click the blue "Deploy" button (top right) > "New deployment".
 * 6. Under "Select type" (gear icon), select "Web app".
 * 7. Fill in:
 *    - Description: "Comrade Waitlist Web App"
 *    - Execute as: "Me (<your-email>)"
 *    - Who has access: "Anyone" (Required so Flask backend can POST to it)
 * 8. Click "Deploy".
 * 9. Authorize the permissions when prompted by Google.
 * 10. Copy the generated "Web app URL" (ends in /exec).
 * 11. Add it to your .env file:
 *     GOOGLE_SHEET_WAITLIST_URL=https://script.google.com/macros/s/.../exec
 * ============================================================================
 */

const WAITLIST_CONFIG = {
  SHEET_NAME: "Waitlist",
  NOTIFICATION_EMAIL: "comradessafety@gmail.com",
  BRAND_NAME: "Comrade",
  BRAND_COLOR: "#970747",
  SEND_CONFIRMATION_EMAIL: true,
  SEND_NOTIFICATION_EMAIL: true,
};

const WAITLIST_HEADERS = [
  "Timestamp",
  "Full Name",
  "Email",
  "Phone Number",
  "Message",
  "Status",
  "Notes",
];

function doGet(e) {
  return ContentService.createTextOutput(
    JSON.stringify({
      status: "active",
      service: "Comrade Waitlist API",
      timestamp: new Date().toISOString(),
    })
  ).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  try {
    if (!e || !e.postData || !e.postData.contents) {
      return jsonResponse({ success: false, error: "Empty request payload." });
    }

    const payload = JSON.parse(e.postData.contents);
    const sheet = getOrCreateWaitlistSheet();

    const timestamp = payload.timestamp || new Date().toISOString();
    const name = payload.name || "N/A";
    const email = payload.email || "N/A";
    const phone = payload.phone || "N/A";
    const message = payload.message || "N/A";

    // Append submission row
    sheet.appendRow([
      timestamp,
      name,
      email,
      phone,
      message,
      "New",
      "",
    ]);

    // Send confirmation email to subscriber
    if (WAITLIST_CONFIG.SEND_CONFIRMATION_EMAIL && email && email !== "N/A") {
      try {
        sendSubscriberConfirmationEmail(name, email);
      } catch (err) {
        console.error("Could not send subscriber confirmation email:", err);
      }
    }

    // Send alert email to Comrade admin/recruiter inbox
    if (WAITLIST_CONFIG.SEND_NOTIFICATION_EMAIL && WAITLIST_CONFIG.NOTIFICATION_EMAIL) {
      try {
        sendAdminNotificationEmail({ timestamp, name, email, phone, message });
      } catch (err) {
        console.error("Could not send admin notification email:", err);
      }
    }

    return jsonResponse({ success: true, message: "Added to waitlist." });
  } catch (error) {
    console.error("Waitlist doPost error:", error);
    return jsonResponse({ success: false, error: error.toString() });
  }
}

function getOrCreateWaitlistSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName(WAITLIST_CONFIG.SHEET_NAME);

  if (!sheet) {
    sheet = ss.insertSheet(WAITLIST_CONFIG.SHEET_NAME);

    // Add styled header row
    sheet.appendRow(WAITLIST_HEADERS);
    const headerRange = sheet.getRange(1, 1, 1, WAITLIST_HEADERS.length);
    headerRange.setBackground(WAITLIST_CONFIG.BRAND_COLOR);
    headerRange.setFontColor("#FFFFFF");
    headerRange.setFontWeight("bold");
    headerRange.setFontSize(11);
    sheet.setFrozenRows(1);

    // Auto-adjust column widths
    for (let i = 1; i <= WAITLIST_HEADERS.length; i++) {
      sheet.setColumnWidth(i, i === 5 ? 320 : 180);
    }
  }

  return sheet;
}

function sendSubscriberConfirmationEmail(name, email) {
  const firstName = name.split(" ")[0] || "there";
  const subject = "Welcome to the Comrade Early Access Waitlist";

  const htmlBody = `
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 580px; margin: 0 auto; padding: 32px 24px; color: #221a18; background-color: #fdf6ee; border-radius: 16px; border: 1px solid #e9dccb;">
      <div style="text-align: center; margin-bottom: 24px;">
        <h1 style="color: #970747; margin: 0; font-size: 26px; font-weight: 800; letter-spacing: -0.5px;">COMRADE</h1>
        <p style="font-size: 12px; text-transform: uppercase; letter-spacing: 2px; color: #6f6460; margin: 4px 0 0;">Comrades Born To Defy</p>
      </div>

      <div style="background-color: #ffffff; padding: 28px; border-radius: 12px; border: 1px solid #e9dccb; box-shadow: 0 4px 12px rgba(94, 47, 32, 0.05);">
        <h2 style="color: #221a18; font-size: 20px; font-weight: 700; margin-top: 0;">You're on the list, ${escapeHtml(firstName)}!</h2>
        <p style="color: #554a46; font-size: 15px; line-height: 1.6;">
          Thank you for joining our early-access waitlist. At Comrade, we believe every woman deserves to move through the world with unshakeable confidence and peace of mind.
        </p>
        <p style="color: #554a46; font-size: 15px; line-height: 1.6;">
          We are actively developing our personal safety devices and intelligent hardware. As we near our pilot program and exclusive release rollouts, you'll be among the first to receive updates and access.
        </p>
        <div style="margin: 24px 0; padding: 16px; background-color: #f9eee2; border-left: 4px solid #970747; border-radius: 6px;">
          <p style="margin: 0; font-size: 14px; color: #221a18; font-style: italic;">
            "We're here not only to defend, but to empower. Every step and tap is a step toward confidence, resilience, and freedom."
          </p>
        </div>
        <p style="color: #6f6460; font-size: 14px; margin-bottom: 0;">
          Warm regards,<br>
          <strong style="color: #221a18;">The Comrade Team</strong>
        </p>
      </div>

      <div style="text-align: center; margin-top: 24px; color: #8e807b; font-size: 12px;">
        &copy; ${new Date().getFullYear()} Comrade Safety. All rights reserved.<br>
        <a href="https://www.comradesafety.com" style="color: #970747; text-decoration: none;">www.comradesafety.com</a>
      </div>
    </div>
  `;

  GmailApp.sendEmail(email, subject, "", {
    htmlBody: htmlBody,
    name: "Comrade Team",
  });
}

function sendAdminNotificationEmail(data) {
  const subject = `[Waitlist Signup] ${data.name} (${data.email})`;

  const htmlBody = `
    <div style="font-family: sans-serif; max-width: 600px; padding: 20px; color: #221a18;">
      <h2 style="color: #970747;">New Comrade Waitlist Signup</h2>
      <table style="width: 100%; border-collapse: collapse; margin-top: 16px;">
        <tr><td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #ddd; width: 140px;">Full Name</td><td style="padding: 8px; border-bottom: 1px solid #ddd;">${escapeHtml(data.name)}</td></tr>
        <tr><td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #ddd;">Email</td><td style="padding: 8px; border-bottom: 1px solid #ddd;"><a href="mailto:${escapeHtml(data.email)}">${escapeHtml(data.email)}</a></td></tr>
        <tr><td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #ddd;">Phone</td><td style="padding: 8px; border-bottom: 1px solid #ddd;">${escapeHtml(data.phone)}</td></tr>
        <tr><td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #ddd;">Timestamp</td><td style="padding: 8px; border-bottom: 1px solid #ddd;">${escapeHtml(data.timestamp)}</td></tr>
        <tr><td style="padding: 8px; font-weight: bold; border-bottom: 1px solid #ddd;">Message</td><td style="padding: 8px; border-bottom: 1px solid #ddd;">${escapeHtml(data.message)}</td></tr>
      </table>
    </div>
  `;

  GmailApp.sendEmail(WAITLIST_CONFIG.NOTIFICATION_EMAIL, subject, "", {
    htmlBody: htmlBody,
    name: "Comrade Waitlist Bot",
  });
}

function jsonResponse(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(
    ContentService.MimeType.JSON
  );
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
