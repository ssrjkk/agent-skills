---
name: electron
description: "Соберите локальное окно Electron с изоляцией рендера и одной узкой функцией IPC на чтение."
category: desktop
tags: [electron, desktop, russian]
models: [sonnet, opus]
version: 1.1
language: ru
original: electron
---

# Electron

> Используйте локальный статический интерфейс и откройте ровно один метод.

## Быстрый старт
Начните в отдельном каталоге и установите поддерживаемый стабильный Electron. В реальном проекте сохраните lockfile и обновляйте Electron.

```bash
mkdir electron-version-lab
cd electron-version-lab
npm init -y
npm install --save-dev --save-exact electron@latest
npm pkg set main=main.cjs scripts.start="electron ."
```

## Когда использовать
- Когда нужна настольная упаковка и контролируемая нативная интеграция.
- Чтобы проверить границы main, preload и renderer.

## Лучшие практики
- Отключайте Node integration в renderer; оставляйте sandbox и context isolation включёнными.
- Проверяйте отправителя и фрейм IPC; не разрешайте произвольные имена каналов.
- Оставляйте пример локальным, запрещайте навигацию и всплывающие окна, применяйте узкую CSP.

## Зависимости
Для установки нужны Node.js LTS/npm; для запуска окна — графическая сессия, которую поддерживает Electron.

## Примеры
Сохраните четыре файла в каталоге проекта. По IPC проходит только строка версии; renderer не читает файлы или секреты.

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

## По шагам
1. Запустите окно.
2. Убедитесь, что показана версия и в консоли нет ошибок.
3. Отдельно проверьте подпись, жизненный цикл ОС, обновления и права приложения.

```bash
npm start
```

## Проверка
Node-тест с подменёнными объектами Electron проверяет только конфигурацию и вызовы. Реальная изоляция требует работающего Electron. Это не упакованное приложение и не аудит безопасности.

## Решение проблем
Если экран пишет Unavailable, проверьте абсолютный путь preload и CSP, а не ослабляйте настройки.

[Security](https://www.electronjs.org/docs/latest/tutorial/security) · [IPC](https://www.electronjs.org/docs/latest/tutorial/ipc) · [Context bridge](https://www.electronjs.org/docs/latest/api/context-bridge)
