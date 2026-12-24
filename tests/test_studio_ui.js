"use strict";

// Run with node --test tests/test_studio_ui.js. No browser dependencies.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

test("Studio preserves camera selection and keeps preview recovery separate from stream recovery", async () => {
  class Option {
    constructor(text, value) { Object.assign(this, { text, value }); }
  }
  const address = {
    options: [],
    selectedOptions: [],
    get value() { return this.selectedOptions[0]?.value || ""; },
    // Like a browser select, assigning an unknown value clears the selection.
    set value(value) { this.selectedOptions = this.options.filter(option => option.value === value); },
    add(option) { this.options.push(option); },
    querySelector() { return this.options[0]; },
    replaceChildren(...options) { this.options = options; },
  };
  const element = () => ({
    value: "", dataset: {}, naturalWidth: 0,
    addEventListener(name, callback) { this[name] = callback; },
    hasAttribute(name) { return Object.hasOwn(this, name); },
    removeAttribute(name) { delete this[name]; this.naturalWidth = 0; },
    querySelectorAll: () => [],
    querySelector: () => null,
  });
  const form = element();
  form.addEventListener = (name, fn) => { form[name] = fn; };
  form.elements = new Proxy({ address }, { get: (fields, name) => fields[name] ??= element() });
  const state = { phase: "idle", settings: { address: "B" }, cameras: [{ address: "A" }] };
  const elements = { "session-form": form };
  let nextPoll;
  const context = {
    Option, AbortController,
    document: {
      ...element(), documentElement: element(),
      getElementById: id => elements[id] ??= element(),
    },
    window: { setTimeout(fn) { nextPoll = fn; }, clearTimeout() {} },
    fetch: async () => ({ ok: true, json: async () => state }),
  };
  vm.runInNewContext(readFileSync(join(__dirname, "../camlink/studio/studio.js"), "utf8"), context);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(address.value, "B");
  state.cameras.push({ address: "B", name: "Pocket" });
  await nextPoll();
  assert.equal(address.value, "B");
  assert.equal(address.selectedOptions[0].text, "Pocket");
  assert.equal(address.options.length, 3);
  address.value = "A";
  state.profiles = { A: { mode: "rtmp", network: "lan", ssid: "Studio", virtual_camera: false } };
  form.elements.password.value = "temporary";
  form.change({ target: address });
  assert.equal(form.elements.password.value, "");
  assert.equal(form.elements.ssid.value, "Studio");
  assert.equal(form.elements.mode.value, "rtmp");
  assert.equal(form.elements.virtual_camera.checked, false);
  state.cameras.reverse();
  await nextPoll();
  assert.equal(address.value, "A");
  address.value = "B";
  form.change({ target: address });
  assert.equal(form.elements.ssid.value, "");
  assert.equal(form.elements.mode.value, "liveview");
  assert.equal(form.elements.virtual_camera.checked, true);

  state.phase = "live";
  state.preview = true;
  state.message = "Receiving video.";
  state.virtual_camera = "unavailable";
  await nextPoll();
  const image = elements["preview-image"];
  const retry = elements["monitor-retry-button"];
  const announcement = elements["preview-status"];
  assert.equal(image.src, "/preview.mjpg");
  assert.equal(image.hidden, true, "wait for the first preview frame");
  assert.match(elements["status-message"].textContent, /Virtual camera unavailable/);
  image.naturalWidth = 1920;
  image.load();
  assert.equal(image.hidden, false);

  image.error();
  assert.equal(retry.hidden, false);
  assert.equal(retry.textContent, "Retry preview");
  assert.match(announcement.textContent, /Preview lost/);
  await nextPoll();
  assert.equal(image.hasAttribute("src"), false, "wait before the automatic retry");
  retry.click();
  assert.equal(image.src, "/preview.mjpg");
  image.naturalWidth = 1920;
  image.load();
  assert.equal(retry.hidden, true);
  assert.equal(announcement.textContent, "Preview restored.");
  await nextPoll();
  assert.equal(announcement.textContent, "Preview restored.");

  state.phase = "starting";
  state.preview = false;
  state.stream_interrupted = true;
  await nextPoll();
  assert.equal(elements["phase-label"].textContent, "Video interrupted");
  assert.equal(elements["preview-title"].textContent, "Camera video interrupted");
  assert.equal(announcement.textContent, "");
  state.phase = "error";
  await nextPoll();
  assert.equal(retry.hidden, false);
  assert.equal(retry.textContent, "Retry stream");
  form.requestSubmit = (button) => { form.submitter = button; };
  retry.click();
  assert.equal(form.submitter, elements["start-button"]);
});
