import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";

const source = (await readFile(new URL("../background.js", import.meta.url), "utf8"))
  .replace("./analyzer.mjs", new URL("../analyzer.mjs", import.meta.url).href);
const moduleUrl = `data:text/javascript;base64,${Buffer.from(source).toString("base64")}`;
const ids = ["cg-shield-check-selection", "cg-shield-check-link"];
let generation = 0;

// Keep the browser's registry alive when loading a new worker module. Each
// menu operation completes on a later tick, including failures and create().
async function browser(t) {
  const registry = new Map();
  const state = {enabled:true, paused:false, siteOrigins:[]};
  const calls = [], errors = [];
  let pending = 0, overlap = false, duplicate = false, fail;
  const event = () => ({addListener(fn) { this.fire = fn; }});
  const runtime = { id:"cg", getURL:path=>`chrome-extension://cg/${path}`,
    onInstalled:event(), onStartup:event(), onMessage:event() };
  function operation(name, done, change) {
    calls.push(name);
    if (++pending > 1) overlap = true;
    setImmediate(() => {
      --pending;
      if (name === fail) {
        fail = undefined;
        runtime.lastError = {message:"synthetic API failure"};
      } else change();
      done();
      delete runtime.lastError;
    });
  }
  const menus = {
    onClicked:event(),
    removeAll(done) { operation("remove", done, () => registry.clear()); },
    create(item, done) {
      operation("create", done, () => {
        if (registry.has(item.id)) {
          duplicate = true;
          runtime.lastError = {message:`duplicate id ${item.id}`};
        } else registry.set(item.id,item);
      });
      return item.id;
    },
    update(id, options, done) {
      operation("update", done, () => {
        if (!registry.has(id)) runtime.lastError = {message:`Missing ${id}`};
        else Object.assign(registry.get(id),options);
      });
    },
  };
  globalThis.chrome = {runtime,contextMenus:menus,
    storage:{local:{get:async()=>({...state})},onChanged:event()},
    scripting:{getRegisteredContentScripts:async()=>[]},
    tabs:{onUpdated:event(),onRemoved:event(),create:async()=>{},query:async()=>[]},
  };
  t.after(() => {
    delete globalThis.chrome;
    assert.equal(overlap,false,"menu API calls overlapped");
    assert.equal(duplicate,false,"a duplicate create was attempted");
  });
  const restart = () => import(`${moduleUrl}#${++generation}`);
  const install = (reason="install") => runtime.onInstalled.fire({reason});
  const sync = () => new Promise(resolve => runtime.onMessage.fire(
    {type:"CG_SYNC_PROTECTION"},{id:"cg"},resolve));
  function verify(visible=true) {
    assert.deepEqual([...registry.keys()],ids);
    assert.deepEqual([...registry.values()].map(entry=>entry.contexts),[["selection"],["link"]]);
    for (const menu of registry.values()) assert.equal(menu.visible,visible);
  }
  await restart();
  return {registry,state,calls,menus,runtime,install,restart,sync,verify,errors,
    failNext(name) {
      fail = name;
      return new Promise(resolve=>{
        t.mock.method(console,"error",(_,error)=>{
          errors.push(error.message);
          resolve();
        });
      });
    }};
}

test("fresh install awaits removal and both successful creates",async t=>{
  const b=await browser(t);
  b.install();
  assert.deepEqual(await b.sync(),{ok:true});
  b.verify();
  assert.deepEqual(b.calls,["remove","create","create"]);
});

for (const action of ["reload","update"]) {
  test(`${action} replaces existing entries once, including stale titles`,async t=>{
    const b=await browser(t);
    b.install();
    await b.sync();
    if (action==="reload") b.registry.clear();
    else b.registry.get(ids[0]).title="stale";
    await b.restart();
    b.install("update"); // Chrome treats an unpacked reload as an update.
    await b.sync();
    b.verify();
    assert.equal(b.registry.get(ids[0]).title,"Check selection with CG Shield");
    assert.equal(b.calls.filter(x=>x==="remove").length,2);
  });
}

test("worker wake and browser startup preserve the existing registry",async t=>{
  const b=await browser(t);
  b.install();
  await b.sync();
  b.calls.length=0;
  await b.restart();
  b.runtime.onStartup.fire();
  b.install("chrome_update");
  chrome.storage.onChanged.fire({siteOrigins:{}},"local");
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepEqual(b.calls,[]);
  await b.sync();
  assert.deepEqual(b.calls,["update","update"]);
  b.verify();
});

test("repeated and concurrent lifecycle, storage and popup sync never duplicate IDs",async t=>{
  const b=await browser(t);
  b.install();
  await Promise.all(Array.from({length:20},()=>{
    b.install("update");
    chrome.storage.onChanged.fire({enabled:{}},"local");
    return b.sync();
  }));
  b.install();
  await b.sync();
  assert.deepEqual(b.calls,["remove","create","create"]);
  b.verify();
  b.state.paused=true;
  chrome.storage.onChanged.fire({paused:{}},"local");
  await b.sync();
  b.verify(false);
  b.state.paused=false;
  await b.sync();
  b.verify();
  assert.equal(b.calls.filter(x=>x==="create").length,2);
});

test("failed removal reports lastError and never creates over existing menus",async t=>{
  const b=await browser(t);
  b.registry.set(ids[0],{});
  const reported=b.failNext("remove");
  b.install();
  await reported;
  assert.deepEqual(b.calls,["remove"]);
  assert.match(b.errors[0],/removeAll: synthetic API failure/);
  assert.equal((await b.sync()).ok,true);
  b.verify();
});

test("rejected create reports the failure and a later sync repairs the pair",async t=>{
  const b=await browser(t);
  const create=b.menus.create;
  b.failNext("remove");
  b.install();
  b.menus.create=()=>Promise.reject(new Error("create rejected"));
  assert.deepEqual(await b.sync(),{ok:false,reason:"menu_sync_failed"});
  assert.match(b.errors.at(-1),/create rejected/);
  b.menus.create=create;
  await b.sync();
  b.verify();
});
