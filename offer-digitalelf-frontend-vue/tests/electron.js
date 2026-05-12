import electron from "electron";

const { app, BrowserWindow } = electron;

function createWindow() {
  const win = new BrowserWindow({
    width: 1440,
    height: 900,
    resizable: false,
    maximizable: false,
    fullscreenable: false,
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  win.loadURL("http://localhost:5173/");
}

app.whenReady().then(() => {
  createWindow();
});
