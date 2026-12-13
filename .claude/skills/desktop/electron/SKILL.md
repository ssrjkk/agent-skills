---
name: electron
description: "Build a local Electron window with isolated rendering and one narrow read-only IPC function."
category: desktop
tags: [electron, desktop, react, native, cross-platform]
models: [sonnet, opus, gpt-6, gemini-3, glm-5]
version: 1.1.0
created: 2026-05-14
updated: 2026-12-13
---

# Electron

> Use static local content for the first window and expose one purpose-specific method.

## Quick Start
Use a disposable directory and install a supported stable Electron release. Save the lockfile in a real app; keep Electron updated.

```bash
mkdir electron-version-lab
cd electron-version-lab
npm init -y
npm install --save-dev --save-exact electron@latest
npm pkg set main=main.cjs scripts.start="electron ."
```

## When to Use
- When desktop packaging and controlled native integration justify an Electron app.
- To check the separation between main, preload and renderer.

## Best Practices
- Disable Node integration in the renderer; keep sandboxing and context isolation enabled.
- Verify IPC sender and frame, expose one method per capability, and don't forward arbitrary channel names.
- Keep the lab local; suppress navigation/popups and use a narrow content policy.

## Dependencies
Node.js LTS/npm for installation and a graphical session supported by Electron to launch the window.

## Examples
Save these four files in the app directory. Only a version string crosses IPC; no files or secrets are read by the renderer.

`main.cjs`

```javascript
const { app, BrowserWindow, ipcMain } = require("electron");
const path = require("node:path");
const { pathToFileURL } = require("node:url");

app.whenReady().then(() => {
  const page = path.join(__dirname, "index.html");
  const pageUrl = pathToFileURL(page).href;
  const win = new BrowserWindow({
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false,
    },
  });
  win.webContents.setWindowOpenHandler(() => ({ action: "deny" }));
  win.webContents.on("will-navigate", (event) => event.preventDefault());
  ipcMain.handle("lab:version", (event) => {
    if (event.sender !== win.webContents ||
        event.senderFrame !== win.webContents.mainFrame ||
        event.senderFrame?.url !== pageUrl) {
      throw new Error("Unexpected sender");
    }
    return app.getVersion();
  });
  win.loadFile(page).catch((error) => {
    console.error(error);
    app.quit();
  });
});
app.on("window-all-closed", () => app.quit());
```

`preload.cjs`

```javascript
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("lab", {
  getVersion: () => ipcRenderer.invoke("lab:version"),
});
```

`renderer.js`

```javascript
const value = document.querySelector("#version");
window.lab.getVersion().then((version) => {
  value.textContent = version;
}).catch(() => {
  value.textContent = "Unavailable";
});
```

`index.html`

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'">
<title>Version lab</title>
<h1>Version lab</h1>
<p>Application version: <output id="version">Loading…</output></p>
<script src="./renderer.js" defer></script>
</html>
```

## Step-by-Step
1. Launch the window.
2. Verify the version appears and console has no errors.
3. Check signing, OS lifecycle, updates and app-specific permissions separately.

```bash
npm start
```

## Validation
A Node test with mocked Electron objects can verify intended configuration and method wiring only. Actual renderer isolation needs an Electron runtime. This is not a packaged application or a security audit.

## Troubleshooting
Check the absolute preload path and CSP before loosening preferences if the display says Unavailable.

[Security](https://www.electronjs.org/docs/latest/tutorial/security) · [IPC](https://www.electronjs.org/docs/latest/tutorial/ipc) · [Context bridge](https://www.electronjs.org/docs/latest/api/context-bridge)
