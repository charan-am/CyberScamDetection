/**
 * MV3 service worker for CG Shield.
 *
 * The extension is user-triggered. It creates one context-menu item for selected
 * text, respects the enabled/paused state saved by the popup, and opens the
 * extension's own page with that selection in the URL fragment. It does not read
 * pages, cookies, forms, passwords or history, and it keeps no stored copy of
 * the text.
 */

const MENU_ID = "cg-shield-check-selection";
const MAX_SELECTION_CHARS = 4000;
const WINDOW_WIDTH = 460;
const WINDOW_HEIGHT = 760;
const STATE_DEFAULTS = { enabled: true, paused: false };

function readState() {
  return chrome.storage.local.get(STATE_DEFAULTS);
}

async function syncMenu() {
  const state = await readState();
  chrome.contextMenus.removeAll(() => {
    if (!state.enabled || state.paused) {
      return;
    }
    chrome.contextMenus.create({
      id: MENU_ID,
      title: "Check selection with CG Shield",
      contexts: ["selection"],
    });
  });
}

chrome.runtime.onInstalled.addListener(syncMenu);
chrome.runtime.onStartup.addListener(syncMenu);
chrome.storage.onChanged.addListener(syncMenu);

chrome.contextMenus.onClicked.addListener((info) => {
  if (info.menuItemId !== MENU_ID) {
    return;
  }
  readState().then((state) => {
    if (!state.enabled || state.paused) {
      return;
    }
    const selected =
      typeof info.selectionText === "string" ? info.selectionText.trim() : "";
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
});
