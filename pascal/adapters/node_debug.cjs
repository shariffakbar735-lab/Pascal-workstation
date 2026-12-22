// The inspector connects within the child process, without opening a debug port.
const { Worker, isMainThread, workerData } = require("node:worker_threads");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
if (isMainThread) {
  const [file, config] = process.argv.slice(2);
  const worker = new Worker(__filename, { workerData: { file, config } });
  const timeout = setTimeout(() => {
    throw Error("Inspector unavailable");
  }, 12000);
  worker.once("message", () => {
    clearTimeout(timeout);
    worker.unref();
    process.once("beforeExit", () => fs.writeSync(1, '{"done":true}\n'));
    process.argv = [process.execPath, file];
    process.stdout.write = process.stderr.write.bind(process.stderr);
    import(pathToFileURL(file).href).catch((e) => {
      console.error(e);
      process.exitCode = 1;
    });
  });
} else {
  const { file, config } = workerData;
  const keepAlive = setInterval(() => {}, 1000);
  const [breakpoints, watches] = JSON.parse(config);
  const url = pathToFileURL(file).href;
  const session = new (require("node:inspector").Session)();
  session.connectToMainThread();
  const post = (op, args = {}) =>
    new Promise((resolve, reject) =>
      session.post(op, args, (err, r) => (err ? reject(err) : resolve(r))),
    );
  const scripts = new Map();
  session.on("Debugger.scriptParsed", ({ params: p }) => scripts.set(p.scriptId, p.url));
  let first,
    paused = false;
  const here = (f) => scripts.get(f.location.scriptId) === url;
  session.on("Debugger.paused", async ({ params: p }) => {
    try {
      if (!here(p.callFrames[0])) {
        await post(p.callFrames.some(here) ? "Debugger.stepOut" : "Debugger.resume");
        return;
      }
      if (first) {
        await post("Debugger.removeBreakpoint", { breakpointId: first });
        first = null;
      }
      const stack = p.callFrames
        .filter(here)
        .slice(0, 32)
        .map((f) => ({ file, function: f.functionName || "(module)", line: f.location.lineNumber + 1 }));
      const variables = Object.create(null);
      for (const scope of p.callFrames[0].scopeChain.slice(0, 5)) {
        if (!scope.object.objectId || scope.type === "global") continue;
        const props = (
          await post("Runtime.getProperties", {
            objectId: scope.object.objectId,
            ownProperties: true,
            generatePreview: false,
          })
        ).result;
        for (const { name, value } of props.slice(0, 60)) {
          if (!value || Object.hasOwn(variables, name)) continue;
          variables[name] = /password|token|secret|key|credential|auth/i.test(name)
            ? "[redacted]"
            : String(value.value ?? "<" + value.type + ">").slice(0, 180);
        }
      }
      paused = true;
      fs.writeSync(
        1,
        JSON.stringify({
          line: stack[0].line,
          stack,
          variables,
          watches: Object.fromEntries(watches.map((k) => [k, variables[k] ?? "<unbound>"])),
        }) + "\n",
      );
    } catch (e) {
      fs.writeSync(2, "Inspector error\n");
      await post("Debugger.resume").catch(() => {});
    }
  });
  const methods = {
    pause: "pause",
    continue: "resume",
    into: "stepInto",
    over: "stepOver",
    out: "stepOut",
  };
  async function start() {
    await post("Debugger.enable");
    for (const line of [...new Set([1, ...breakpoints])]) {
      const { breakpointId } = await post("Debugger.setBreakpointByUrl", { url, lineNumber: line - 1 });
      if (line === 1 && !breakpoints.includes(1)) first = breakpointId;
    }
    let pending = "";
    const read = () =>
      fs.read(0, Buffer.alloc(512), 0, 512, null, (err, n, b) => {
        if (err || !n) return;
        pending += b.toString("ascii", 0, n);
        let index;
        while ((index = pending.indexOf("\n")) >= 0) {
          const cmd = pending.slice(0, index).trim();
          pending = pending.slice(index + 1);
          if (Object.hasOwn(methods, cmd) && (paused || cmd === "pause")) {
            paused = false;
            post("Debugger." + methods[cmd]).catch(() => {});
          }
        }
        read();
      });
    read();
    require("node:worker_threads").parentPort.postMessage("ready");
  }
  start().catch((e) => {
    fs.writeSync(2, "Node inspector initialization failed\n");
    process.exit(1);
  });
}
