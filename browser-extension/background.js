/**
 * Minimal MV3 service worker for the CyberGuardian selection check.
 *
 * It creates one context-menu item for selected text and opens the extension's
 * own popup page with that selection in the URL fragment. It does not read
 * pages, tabs, cookies or history, and it keeps no stored copy of the text.
 */

const MENU_ID = "cyberguardian-analyze-selection";
const MAX_SELECTION_CHARS = 4000;
const WINDOW_WIDTH = 460;
const WINDOW_HEIGHT = 720;

function ensureMenu() {
  chrome.contextMenus.removeAll(() => {
    chrome.contextMenus.create({
      id: MENU_ID,
      title: "Analyze with CyberGuardian",
      contexts: ["selection"],
    });
  });
}

chrome.runtime.onInstalled.addListener(ensureMenu);
chrome.runtime.onStartup.addListener(ensureMenu);

chrome.contextMenus.onClicked.addListener((info) => {
  if (info.menuItemId !== MENU_ID) {
    return;
  }
  const selected = typeof info.selectionText === "string" ? info.selectionText.trim() : "";
  if (!selected) {
    return;
  }
  const text = selected.slice(0, MAX_SELECTION_CHARS);
  const page = chrome.runtime.getURL("popup.html");
  const url = `${page}#selection=${encodeURIComponent(text)}`;
  chrome.windows.create({
    url,
    type: "popup",
    width: WINDOW_WIDTH,
    height: WINDOW_HEIGHT,
  });
});
