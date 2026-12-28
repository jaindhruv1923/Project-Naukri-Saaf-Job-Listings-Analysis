// Opens the side panel for the current tab when the extension icon is clicked.
/**
 * @param {chrome.tabs.Tab} tab
 */
chrome.action.onClicked.addListener((tab) => {
  if (tab && tab.id) {
    chrome.sidePanel.open({ tabId: tab.id });
  }
});

// Let the side panel stay open across page navigations on supported sites.
chrome.sidePanel
  .setPanelBehavior({ openPanelOnActionClick: true })
  .catch((/** @type {Error} */ error) => console.error(error));
