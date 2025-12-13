const { chromium } = require("playwright");

(async () => {
  const url = process.argv[2];
  if (!url) {
    console.error("❌ Please provide a Google Meet URL as an argument.");
    process.exit(1);
  }

  console.log(`✅ Opening Google Meet: ${url}`);

  // Use persistent context with a clean profile folder
  const userDataDir = "chrome-profile";

  const context = await chromium.launchPersistentContext(userDataDir, {
    headless: false, // show the browser so you can see
    args: [
      "--use-fake-ui-for-media-stream", // auto allow mic/camera
      "--disable-blink-features=AutomationControlled",
    ],
  });

  const page = await context.newPage();
  await page.goto(url, { waitUntil: "load" });

  try {
    // Wait for one of the join buttons
    const joinNowBtn = page.locator('button:has-text("Join now")');
    const askToJoinBtn = page.locator('button:has-text("Ask to join")');

    if (await joinNowBtn.first().isVisible({ timeout: 10000 }).catch(() => false)) {
      console.log("👉 Clicking 'Join now'");
      await joinNowBtn.first().click();
    } else if (await askToJoinBtn.first().isVisible({ timeout: 10000 }).catch(() => false)) {
      console.log("👉 Clicking 'Ask to join'");
      await askToJoinBtn.first().click();
    } else {
      console.log("⚠️ Could not find Join button. Meeting may have different UI.");
    }
  } catch (err) {
    console.error("❌ Error while trying to join:", err);
  }

  // Keep browser open so bot stays in the meeting
})();
