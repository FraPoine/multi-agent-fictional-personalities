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
