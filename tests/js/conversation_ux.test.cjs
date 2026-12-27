"use strict";

// Exercise the shipped JavaScript with Node's built-in VM/assert; no dependencies.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const source = fs.readFileSync(path.join(__dirname, "../../src/multi_agent_personalities/web/static/conversation.js"), "utf8");
const context = vm.createContext({ document: { querySelector: () => null } });
vm.runInContext(source, context);
const characters = ["Sherlock Holmes", "Hercule Poirot", "Professor Layton", "Kogoro Mori", "The Little Prince"].map((name, index) => ({
    name, amplificationSupported: index < 3, mockItalianSupported: index < 4
}));
const defaults = {
    selected: characters, scenarioId: "", amplification: "off", provider: "mock",
    language: "en", minimumTurns: 2, maximumTurns: 12
};
const guidance = (overrides = {}) => context.conversationGuidance({ ...defaults, ...overrides });
let checks = 0;
function check(condition) { assert.ok(condition); checks++; }

for (let count = 2; count <= 5; count++) {
    check(guidance({ selected: characters.slice(0, count) }).recommendation.includes(`${2 * count} turns`));
}
check(guidance({ selected: [] }).recommendation.includes("at least two"));
check(guidance({ selected: characters.slice(0, 1) }).recommendation.includes("at least two"));
const seven = [...characters, { name: "Sixth" }, { name: "Seventh" }];
check(guidance({ selected: seven }).recommendation.includes("above the 12-turn limit"));
check(guidance({ maximumTurns: 8 }).recommendation.includes("above the 8-turn limit"));
check(guidance().scenarioError === "");
check(guidance({ scenarioId: "museum" }).scenarioError.includes("5 are selected"));
check(guidance({ selected: characters.slice(0, 3), scenarioId: "museum" }).scenarioError === "");
check(guidance({ selected: characters.slice(0, 2), scenarioId: "museum" }).scenarioError.includes("exactly three"));
check(guidance().amplificationError === "");
check(guidance({ amplification: "behavioral_v1" }).amplificationError.includes("requires Copilot"));
const incompatible = guidance({ amplification: "behavioral_v1", provider: "copilot" });
check(incompatible.amplificationError.includes("Kogoro Mori, The Little Prince"));
check(guidance({ selected: characters.slice(0, 3), amplification: "behavioral_v1", provider: "copilot" }).amplificationError === "");
check(guidance().translationWarning === "");
check(guidance({ language: "it" }).translationWarning.includes("The Little Prince"));
check(guidance({ language: "it" }).translationWarning.includes("English artifacts will be saved"));
check(guidance({ language: "it", provider: "copilot" }).translationWarning === "");
check(guidance({ language: "it", selected: characters.slice(0, 4) }).translationWarning === "");

// Exercise actual DOM wiring with small controls; browser inspection supplements
// these checks and is required before claiming rendered accessibility/layout.
function element(value = "", dataset = {}) {
    const listeners = {};
    return {
        value, dataset, textContent: "", hidden: true, checked: true, min: "2", max: "12",
        addEventListener(type, callback) { (listeners[type] ??= []).push(callback); },
        emit(type) { (listeners[type] ?? []).forEach((fn) => fn({ type })); },
        setCustomValidity(message) { this.validityMessage = message; }
    };
}
const inputs = characters.map((item) => element("", {
    displayName: item.name, amplificationSupported: String(item.amplificationSupported),
    mockItalianSupported: String(item.mockItalianSupported)
}));
const controls = {
    "#turn-count": element("7"), "#scenario-id": element(""),
    "#trait-amplification": element("off"), "#provider": element("mock"),
    "#output-language": element("en"), "#turn-recommendation": element(),
    "#scenario-compatibility": element(), "#amplification-compatibility": element(),
    "#translation-availability": element()
};
const form = { querySelector: (selector) => controls[selector], querySelectorAll: () => inputs };
const pageshow = [];
context.document.querySelector = () => form;
context.window = { addEventListener: (event, callback) => pageshow.push(callback) };
context.initializeConversationGuidance();
check(controls["#turn-recommendation"].textContent.includes("10 turns"));
check(controls["#turn-count"].value === "7");
for (const index of [4, 3]) inputs[index].checked = false;
inputs[3].emit("change");
check(controls["#turn-recommendation"].textContent.includes("6 turns"));
check(controls["#turn-count"].value === "7");
controls["#turn-count"].value = "invalid server value";
inputs[4].checked = true;
inputs[4].emit("change");
check(controls["#turn-count"].value === "invalid server value");
controls["#scenario-id"].value = "museum";
controls["#scenario-id"].emit("change");
check(controls["#scenario-id"].validityMessage.includes("4 are selected"));
check(controls["#scenario-compatibility"].hidden === false);
inputs[4].checked = false;
inputs[4].emit("change");
check(controls["#scenario-id"].validityMessage === "");
check(controls["#scenario-compatibility"].hidden === true);
controls["#trait-amplification"].value = "behavioral_v1";
controls["#trait-amplification"].emit("change");
check(controls["#trait-amplification"].validityMessage.includes("requires Copilot"));
controls["#provider"].value = "copilot";
controls["#provider"].emit("change");
check(controls["#trait-amplification"].validityMessage === "");
inputs[4].checked = true;
inputs[4].emit("change");
check(controls["#trait-amplification"].validityMessage.includes("The Little Prince"));
controls["#provider"].value = "mock";
controls["#output-language"].value = "it";
controls["#output-language"].emit("change");
check(controls["#translation-availability"].hidden === false);
check(controls["#output-language"].value === "it");
check(inputs[4].checked === true);
controls["#provider"].value = "copilot";
pageshow.forEach((callback) => callback({ persisted: true }));
check(controls["#translation-availability"].hidden === true);
check(controls["#output-language"].value === "it");
console.log(`${checks} JavaScript assertions passed`);

// Exercise contextual visibility and successful-control submission together.
const settings = Object.fromEntries([
    ["scenario-id", ""], ["topic", "My editable topic"], ["inactive-topic", ""],
    ["information-mode", "shared"], ["evidence-rotation", "2"],
    ["provider", "mock"], ["copilot-selection-mode", "fusion"],
    ["copilot-model", "my-fixed-model"], ["copilot-fusion-tier", "high"],
    ["advanced-settings", ""], ...["topic", "information", "rotation", "copilot-selection", "copilot-model", "fusion-tier"].map((id) => [`${id}-group`, ""])
].map(([id, value]) => [`#${id}`, element(value)]));
const advanced = settings["#advanced-settings"];
advanced.open = false;
advanced.contains = (target) => target === settings["#copilot-model"];
let invalidHandler;
const settingsForm = {
    querySelector: (selector) => settings[selector],
    addEventListener(type, callback, capture) {
        if (type === "invalid") { assert.equal(capture, true); invalidHandler = callback; }
    }
};
context.document.querySelector = () => settingsForm;
context.document.querySelectorAll = () => [];
context.initializeConversationSettings();
const get = (id) => settings[`#${id}`];
const change = (id, value) => { get(id).value = value; get(id).emit("change"); };
const submitted = () => Object.fromEntries([
    "topic", "information-mode", "evidence-rotation", "copilot-selection-mode", "copilot-model", "copilot-fusion-tier"
].filter((id) => !get(id).disabled).map((id) => [id, get(id).value]));
check(!get("topic-group").hidden && !get("topic").disabled);
check(get("information-group").hidden && get("rotation-group").hidden);
check(get("copilot-selection-group").hidden && get("copilot-model-group").hidden && get("fusion-tier-group").hidden);
assert.deepEqual(submitted(), { topic: "My editable topic" });
change("scenario-id", "museum");
check(get("topic-group").hidden && get("topic").disabled);
check(!get("information-group").hidden && get("rotation-group").hidden);
check(get("inactive-topic").value === "My editable topic" && !get("inactive-topic").disabled);
assert.deepEqual(submitted(), { "information-mode": "shared" });
change("information-mode", "distributed");
check(!get("rotation-group").hidden);
check(submitted()["evidence-rotation"] === "2");
change("information-mode", "shared");
check(!("evidence-rotation" in submitted()));
change("information-mode", "distributed");
check(get("evidence-rotation").value === "2");
change("scenario-id", "");
check(get("topic").value === "My editable topic" && !get("topic-group").hidden);
check(get("information-mode").value === "distributed" && !("information-mode" in submitted()));
change("provider", "copilot");
check(!get("copilot-selection-group").hidden && !get("fusion-tier-group").hidden);
check(get("copilot-model-group").hidden && get("copilot-model").disabled && !get("copilot-model").required);
check(submitted()["copilot-fusion-tier"] === "high");
check(!advanced.open); // Closing details never disables active settings.
change("copilot-selection-mode", "fixed");
check(!get("copilot-model-group").hidden && get("copilot-model").required);
check(get("fusion-tier-group").hidden && !("copilot-fusion-tier" in submitted()));
check(submitted()["copilot-model"] === "my-fixed-model");
change("provider", "mock");
check(!get("copilot-model").required && !("copilot-model" in submitted()));
change("provider", "copilot");
check(get("copilot-model").value === "my-fixed-model" && get("copilot-selection-mode").value === "fixed");
change("copilot-selection-mode", "");
check(!get("copilot-model").disabled && !get("copilot-model").required && get("copilot-fusion-tier").disabled);
change("copilot-selection-mode", "fusion");
check(get("copilot-fusion-tier").value === "high" && get("copilot-model").value === "my-fixed-model");
invalidHandler({ target: get("copilot-model") });
check(advanced.open);
console.log(`${checks} JavaScript assertions passed including conditional submission`);
