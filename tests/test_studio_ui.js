"use strict";

// Run with node --test tests/test_studio_ui.js. No browser dependencies.
const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { join } = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

test("Studio restores a camera absent from the initial list and keeps manual changes", async () => {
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
    value: "", dataset: {}, addEventListener() {}, removeAttribute() {}, querySelectorAll: () => [],
    querySelector: () => null,
  });
  const form = element();
  form.addEventListener = (name, fn) => { form[name] = fn; };
  form.elements = new Proxy({ address }, { get: (fields, name) => fields[name] ??= element() });
  const state = { phase: "idle", settings: { address: "B" }, cameras: [{ address: "A" }] };
  let nextPoll;
  const context = {
    Option, AbortController,
    document: {
      ...element(), documentElement: element(),
      getElementById: id => id === "session-form" ? form : element(),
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
});
