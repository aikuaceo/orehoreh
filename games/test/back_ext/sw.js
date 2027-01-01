self.goBack = async () => { const [t] = await chrome.tabs.query({active: true}); try { await chrome.tabs.goBack(t.id); return 'ok'; } catch (e) { return String(e); } };
