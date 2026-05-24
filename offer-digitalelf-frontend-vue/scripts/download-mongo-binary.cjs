/**
 * @file MongoDB 二进制文件下载脚本 —— 从官方源下载 Windows 版 MongoDB 并提取 mongod.exe
 * 用于构建时将特定版本的 MongoDB 内嵌到 Electron 应用中
 *
 * 关键依赖：
 *   yauzl —— ZIP 解压库
 */

const fs = require("fs");
const fsp = require("fs/promises");
const path = require("path");
const { pipeline } = require("stream/promises");
const yauzl = require("yauzl");

const VERSION = "7.0.14";
const DOWNLOAD_URL = `https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-${VERSION}.zip`;
const OUTPUT_DIR = path.resolve(__dirname, "..", "mongodb-binary");
const ZIP_PATH = path.join(OUTPUT_DIR, "mongodb.zip");
const MONGOD_PATH = path.join(OUTPUT_DIR, "mongod.exe");

function extractMongod(zipPath2, outputPath) {
  return new Promise((resolve, reject) => {
    yauzl.open(zipPath2, { lazyEntries: true }, (err, zipfile) => {
      if (err || !zipfile) return reject(err || new Error("No zipfile"));
      zipfile.readEntry();
      zipfile.on("end", () => resolve());
      zipfile.on("entry", (entry) => {
        if (!/bin\/mongod\.exe$/i.test(entry.fileName)) {
          return zipfile.readEntry();
        }
        zipfile.openReadStream(entry, (err2, r) => {
          if (err2 || !r) return reject(err2 || new Error("No read stream"));
          const ws = fs.createWriteStream(outputPath);
          ws.on("finish", () => zipfile.readEntry());
          r.pipe(ws);
        });
      });
    });
  });
}

async function main() {
  try {
    await fsp.access(MONGOD_PATH);
    console.log(`MongoDB binary already exists at: ${MONGOD_PATH}`);
    return;
  } catch {
    // not found, continue
  }

  await fsp.mkdir(OUTPUT_DIR, { recursive: true });

  console.log(`Downloading MongoDB ${VERSION} from ${DOWNLOAD_URL}...`);
  const res = await fetch(DOWNLOAD_URL);
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);

  const total = parseInt(res.headers.get("content-length") || "0", 10);
  let downloaded = 0;

  const file = fs.createWriteStream(ZIP_PATH);
  const reader = res.body.getReader();

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    downloaded += value.length;
    file.write(value);
    if (total > 0) {
      process.stdout.write(
        `\r  ${(downloaded / 1024 / 1024).toFixed(1)} / ${(total / 1024 / 1024).toFixed(1)} MB`,
      );
    } else {
      process.stdout.write(`\r  ${(downloaded / 1024 / 1024).toFixed(1)} MB downloaded`);
    }
  }
  file.end();
  await new Promise((r) => file.on("finish", r));
  console.log("\nDownload complete.");

  console.log("Extracting mongod.exe...");
  await extractMongod(ZIP_PATH, MONGOD_PATH);

  console.log("Cleaning up zip...");
  await fsp.unlink(ZIP_PATH);

  console.log(`Done! Binary at: ${MONGOD_PATH}`);
}

main().catch((e) => {
  console.error("Failed:", e.message);
  process.exit(1);
});
