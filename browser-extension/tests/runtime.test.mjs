import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { sendHosted } from "../hosted.mjs";

test("cancelling before or during a hosted check prevents further work", async () => {
  const controller = new AbortController();
  let requests = 0;
  const options = {
    signal: controller.signal,
    fetchImpl: (_, {signal, credentials, redirect}) => {
      requests++;
      assert.equal(credentials, "omit");
      assert.equal(redirect, "error");
      return new Promise((_, reject) => signal.addEventListener("abort", () => reject(signal.reason)));
    },
  };
  const run = () => sendHosted("https://example.org/scan", {text:"synthetic"}, options);
  const pending = run();
  controller.abort();
  await assert.rejects(pending, { name:"AbortError" });
  await assert.rejects(run(), { name:"AbortError" });
  assert.equal(requests, 1);
});

test("menus are one-use; session survives worker restart, then revocation clears it", async t => {
  t.mock.timers.enable({apis:["setTimeout"]});
  const origin = "https://example.org";
  const event = () => ({addListener(fn) { this.fire = fn; }});
  let granted = false, injected = 0, url;
  const session = {};
  const local = {enabled:true, paused:false, siteOrigins:[]};
  local.set = async value => Object.assign(local, structuredClone(value));
  const runtime = {id:"test", getURL: path => `chrome-extension://test/${path}`,
    onMessage:event(), onMessageExternal:event(), onStartup:event(), onInstalled:event()};
  globalThis.chrome = {
    runtime, contextMenus:{onClicked:event(), removeAll:fn=>fn(), create(){}},
    windows:{create:options=>{url=options.url;}},
    storage:{onChanged:event(),local:{get:async(defaults)=>({...(defaults||{}),...local}),set:local.set},session:{
      get:async()=>structuredClone(session), set:async value=>Object.assign(session,structuredClone(value)),
    }},
    permissions:{contains:async()=>granted, onRemoved:event(), remove:async()=>{granted=false;}},
    scripting:{getRegisteredContentScripts:async()=>[],executeScript:async()=>injected++},
    tabs:{onUpdated:event(),onRemoved:event(),get:async()=>({url:origin}),
      query:async(_,callback)=>{callback?.([]);return [];},sendMessage:async()=>{}},
  };
  t.after(()=>delete globalThis.chrome);
  const source = (await readFile(new URL("../background.js",import.meta.url),"utf8"))
    .replace("./analyzer.mjs",new URL("../analyzer.mjs",import.meta.url).href);
  const load = n=>import(`data:text/javascript;base64,${Buffer.from(source).toString("base64")}#${n}`);
  await load(1);
  const presence = {type:"CG_PRESENT", nonce:crypto.randomUUID()};
  const website = {origin:"https://cg-shield.vercel.app", frameId:0};
  const query = (sender, message=presence) => {
    let response;
    runtime.onMessageExternal.fire(message,sender,value=>{response=value;});
    return response;
  };
  assert.deepEqual(query(website),presence);
  assert.equal(query({...website,frameId:1}),undefined);
  assert.equal(query({...website,origin:website.origin+".example"}),undefined);
  assert.equal(query({...website,id:"other"}),undefined);
  assert.equal(query(website,{type:"CG_GET_STATUS"}),undefined);
  const call = (type,params={})=>new Promise(resolve=>runtime.onMessage.fire(
    {type,...params},{id:"test",url:runtime.getURL("popup.html")},resolve));
  for (const kind of ["selection","link"]) {
    const value = kind==="selection" ? "private synthetic sample" : `${origin}/private`;
    chrome.contextMenus.onClicked.fire({menuItemId:`cg-shield-check-${kind}`,selectionText:value,linkUrl:value});
    await new Promise(resolve=>setImmediate(resolve));
    assert.ok(!url.includes("private"));
    const token = url.split("#check=")[1];
    assert.deepEqual(await call("CG_TAKE_MENU",{token}),{ok:true,kind,value});
    assert.equal((await call("CG_TAKE_MENU",{token})).ok,false);
  }
  const enable = ()=>call("CG_ENABLE_TAB_PROTECTION",{tabId:7,origin});
  assert.equal((await enable()).ok,false);
  assert.equal(injected,0);
  granted = true;
  assert.equal((await enable()).ok,true);
  assert.equal(injected,1);
  await load(2);
  assert.equal((await call("CG_GET_STATUS")).sessionTabs[7].origin,origin);
  assert.ok(!JSON.stringify(session).includes("private"));
  granted = false;
  await chrome.permissions.onRemoved.fire({origins:[origin+"/*"]});
  assert.deepEqual(session.sessionTabs,{});
  granted = true;
  local.paused = true;
  assert.equal((await enable()).ok,false);

  const first = await call("CG_RECORD_ACTIVITY", {
    kind: "url",
    result: {warningLevel: "medium", statusLabel: "Suspicious indicators detected. Exercise caution."},
  });
  assert.equal(first.activity.scans, 1);
  assert.equal(first.activity.linksChecked, 1);
  assert.equal(first.activity.messagesChecked, 0);
  assert.equal(first.activity.suspicious, 1);
  assert.equal(first.activity.warningsShown, 0);
  assert.equal(first.activity.last.level, "medium");
  await call("CG_RECORD_ACTIVITY", {
    kind: "warning",
    result: {warningLevel: "high", statusLabel: "Suspicious indicators detected. Exercise caution."},
  });
  const second = await call("CG_GET_ACTIVITY");
  assert.equal(second.activity.scans, 1);
  assert.equal(second.activity.warningsShown, 1);
  const stored = JSON.stringify(local.activity);
  assert.ok(!stored.includes("private"));
  assert.ok(!stored.includes(origin));
  assert.ok(!stored.includes("selection"));
  const cleared = await call("CG_CLEAR_ACTIVITY");
  assert.deepEqual(cleared.activity, {
    scans: 0, linksChecked: 0, messagesChecked: 0, suspicious: 0, warningsShown: 0, last: null,
    flaggedLinks: 0, flaggedMessages: 0, pages: 0,
  });

  await call("CG_OPEN_ASSISTANT", {question: "Why was this link flagged?"});
  assert.equal(url, "chrome-extension://test/assistant.html#q=Why%20was%20this%20link%20flagged%3F");
});
