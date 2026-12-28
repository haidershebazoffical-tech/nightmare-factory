import WebVideoCreator from "web-video-creator";
import { spawn } from "node:child_process";
import { setTimeout as delay } from "node:timers/promises";
import fs from "node:fs";
import path from "node:path";
import { performance } from "node:perf_hooks";

const args = Object.fromEntries(process.argv.slice(2).map((v,i,a)=>v.startsWith("--")?[v.slice(2),a[i+1]]:null).filter(Boolean));
const duration = Number(args.duration || 60000);
const width = Number(args.width || 720);
const height = Number(args.height || 1280);
const fps = Number(args.fps || 30);
const output = args.output || "output/videos/webvideo_creator_benchmark.mp4";
fs.mkdirSync(path.dirname(output), { recursive: true });

const server = spawn(process.execPath, ["server.mjs"], { cwd: path.dirname(new URL(import.meta.url).pathname), stdio: "inherit" });
await delay(1000);
const wvc = new WebVideoCreator();
wvc.config({ browserHeadless: true, browserFrameRateLimit: false, debug: true });
const video = wvc.createSingleVideo({
  url: "http://127.0.0.1:4173/horror.html",
  width, height, fps, duration, outputPath: output, showProgress: true,
  videoQuality: 72, audioBitrate: "128k"
});
const started = performance.now();
try {
  const result = await new Promise((resolve,reject)=>{
    video.once("completed", resolve);
    video.once("error", reject);
    video.start();
  });
  const elapsed = (performance.now()-started)/1000;
  console.log(JSON.stringify({status:"completed",duration_ms:duration,width,height,fps,render_seconds:Number(elapsed.toFixed(2)),rtf:Number((duration/1000/elapsed).toFixed(3)),result},null,2));
  console.log(JSON.stringify({budget_target_seconds:60,budget_miss:elapsed>60}));
} catch(error) {
  console.error("RENDER_FAILED", error);
  process.exitCode=1;
} finally {
  server.kill("SIGTERM");
}
