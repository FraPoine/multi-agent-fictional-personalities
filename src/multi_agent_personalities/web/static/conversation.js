"use strict";

function initializeConversationLoading() {
    const form = document.querySelector("[data-conversation-form]");
    const submitButton = document.querySelector("[data-submit-button]");
    const submitLabel = document.querySelector("[data-submit-label]");
    const transcriptPanel = document.querySelector("[data-transcript-panel]");
    const transcriptStatus = document.querySelector("[data-transcript-status]");
    const transcriptBody = document.querySelector("[data-transcript-body]");

    if (
        !form ||
        !submitButton ||
        !submitLabel ||
        !transcriptPanel ||
        !transcriptStatus ||
        !transcriptBody
    ) {
        return;
    }

    const defaultButtonLabel = submitLabel.textContent.trim();
    const serverStatusLabel = transcriptStatus.textContent.trim();
    const serverStatusClass = transcriptStatus.className;
    const serverTranscriptNodes = Array.from(transcriptBody.childNodes);

    form.addEventListener("submit", (event) => {
        if (event.defaultPrevented) return;
        if (form.dataset.submitting === "true") {
            event.preventDefault();
            return;
        }
        if (!form.checkValidity()) {
            event.preventDefault();
            form.reportValidity();
            return;
        }

        form.dataset.submitting = "true";
        form.setAttribute("aria-busy", "true");
        transcriptPanel.setAttribute("aria-busy", "true");

        submitButton.disabled = true;
        submitButton.classList.add("primary-action--loading");
        submitLabel.textContent = "Generating conversation…";

        transcriptStatus.classList.remove(
            "status-label--completed",
            "status-label--failed"
        );
        transcriptStatus.classList.add("status-label--running");
        transcriptStatus.textContent = "Running";

        const loadingState = document.createElement("div");
        loadingState.className = "transcript-loading";
        loadingState.setAttribute("role", "status");
        loadingState.setAttribute("aria-live", "polite");

        const spinner = document.createElement("span");
        spinner.className = "loading-spinner";
        spinner.setAttribute("aria-hidden", "true");

        const heading = document.createElement("h3");
        heading.textContent = "Generating conversation";

        const description = document.createElement("p");
        description.textContent = (
            "The selected characters are generating the conversation."
        );

        loadingState.append(spinner, heading, description);
        transcriptBody.replaceChildren(loadingState);
    });

    window.addEventListener("pageshow", (event) => {
        if (!event.persisted) {
            return;
        }

        delete form.dataset.submitting;
        form.removeAttribute("aria-busy");
        transcriptPanel.removeAttribute("aria-busy");
        submitButton.disabled = false;
        submitButton.classList.remove("primary-action--loading");
        submitLabel.textContent = defaultButtonLabel;
        transcriptStatus.className = serverStatusClass;
        transcriptStatus.textContent = serverStatusLabel;
        transcriptBody.replaceChildren(...serverTranscriptNodes);
    });
}

initializeConversationLoading();

function initializeConversationSettings() {
    const form = document.querySelector("[data-conversation-form]");
    if (!form) return;
    const control = (id) => form.querySelector(`#${id}`);
    const scenario = control("scenario-id");
    const topic = control("topic");
    const mode = control("information-mode");
    const rotation = control("evidence-rotation");
    const provider = control("provider");
    const selection = control("copilot-selection-mode");
    const model = control("copilot-model");
    const tier = control("copilot-fusion-tier");
    const advanced = control("advanced-settings");
    if (!scenario || !topic || !mode || !rotation || !provider || !selection || !model || !tier || !advanced) return;
    const active = (input, groupId, enabled) => {
        input.disabled = !enabled;
        control(groupId).hidden = !enabled;
    };
    const update = () => {
        const predefined = scenario.value !== "";
        const copilot = provider.value === "copilot";
        active(topic, "topic-group", !predefined);
        active(mode, "information-group", predefined);
        active(rotation, "rotation-group", predefined && mode.value === "distributed");
        active(selection, "copilot-selection-group", copilot);
        active(tier, "fusion-tier-group", copilot && selection.value === "fusion");
        // The empty mode retains the existing optional SDK model selection.
        active(model, "copilot-model-group", copilot && selection.value !== "fusion");
        model.required = copilot && selection.value === "fixed";
        document.querySelectorAll("[data-scenario-background-for]").forEach((item) => {
            item.hidden = item.dataset.scenarioBackgroundFor !== scenario.value;
        });
        const inactiveTopic = control("inactive-topic");
        inactiveTopic.value = topic.value;
        inactiveTopic.disabled = !predefined;
    };
    [scenario, mode, provider, selection].forEach((input) => input.addEventListener("change", update));
    topic.addEventListener("input", update);
    // Native validation also runs before the submit event. Reveal the invalid
    // control before the browser focuses it, even when details was closed.
    form.addEventListener("invalid", (event) => {
        if (advanced.contains(event.target)) advanced.open = true;
    }, true);
    window.addEventListener("pageshow", update);
    update();
}

initializeConversationSettings();

function conversationGuidance({
    selected, scenarioId, amplification, provider, language, minimumTurns, maximumTurns
}) {
    const count = selected.length;
    const twoCycles = count * 2;
    let recommendation;
    if (count < 2) {
        recommendation = "Select at least two characters to see a turn recommendation.";
    } else if (twoCycles <= maximumTurns && twoCycles >= minimumTurns) {
        recommendation = `With ${count} characters, ${twoCycles} turns give each character two messages. Your entered turn count is unchanged.`;
    } else {
        recommendation = `Two messages per character would need ${twoCycles} turns, above the ${maximumTurns}-turn limit. Choose between ${minimumTurns} and ${maximumTurns} turns.`;
    }
    const scenarioError = scenarioId && count !== 3
        ? `This scenario requires exactly three characters; ${count} are selected. Select three or choose a free-topic conversation.`
        : "";
    const unsupported = selected.filter((item) => !item.amplificationSupported);
    let amplificationError = "";
    if (amplification === "behavioral_v1") {
        if (provider !== "copilot") {
            amplificationError = "Behavioral V1 requires Copilot. Select Copilot or choose Off.";
        } else if (unsupported.length) {
            amplificationError = `Behavioral V1 has no validated profile for ${unsupported.map((item) => item.name).join(", ")}. Deselect unsupported characters or choose Off.`;
        }
    }
    const missingTranslation = selected.filter((item) => !item.mockItalianSupported);
    const translationWarning = provider === "mock" && language === "it" && missingTranslation.length
        ? `Mock Italian fixtures do not cover ${missingTranslation.map((item) => item.name).join(", ")}. You can continue: English artifacts will be saved, but translation will be unavailable. Choose English or Copilot if appropriate; your language selection is unchanged.`
        : "";
    return { recommendation, scenarioError, amplificationError, translationWarning };
}

function initializeConversationGuidance() {
    const form = document.querySelector("[data-conversation-form]");
    if (!form) return;
    const characters = Array.from(form.querySelectorAll('input[name="characters"]'));
    const turns = form.querySelector("#turn-count");
    const scenario = form.querySelector("#scenario-id");
    const amplification = form.querySelector("#trait-amplification");
    const provider = form.querySelector("#provider");
    const language = form.querySelector("#output-language");
    const recommendation = form.querySelector("#turn-recommendation");
    const scenarioFeedback = form.querySelector("#scenario-compatibility");
    const amplificationFeedback = form.querySelector("#amplification-compatibility");
    const translationFeedback = form.querySelector("#translation-availability");
    if (!turns || !scenario || !amplification || !provider || !language ||
        !recommendation || !scenarioFeedback || !amplificationFeedback || !translationFeedback) return;

    const show = (element, text) => {
        if (element.textContent !== text) element.textContent = text;
        element.hidden = !text;
    };
    const update = () => {
        const guidance = conversationGuidance({
            selected: characters.filter((input) => input.checked).map((input) => ({
                name: input.dataset.displayName,
                amplificationSupported: input.dataset.amplificationSupported === "true",
                mockItalianSupported: input.dataset.mockItalianSupported === "true"
            })),
            scenarioId: scenario.value,
            amplification: amplification.value,
            provider: provider.value,
            language: language.value,
            minimumTurns: Number(turns.min),
            maximumTurns: Number(turns.max)
        });
        show(recommendation, guidance.recommendation);
        show(scenarioFeedback, guidance.scenarioError);
        show(amplificationFeedback, guidance.amplificationError);
        show(translationFeedback, guidance.translationWarning);
        // Native validation stops invalid submissions, including Enter-key submits,
        // without disabling the action or changing any selected configuration.
        scenario.setCustomValidity(guidance.scenarioError);
        amplification.setCustomValidity(guidance.amplificationError);
    };
    [...characters, scenario, amplification, provider, language].forEach((input) => {
        input.addEventListener("change", update);
    });
    window.addEventListener("pageshow", update);
    update();
}

initializeConversationGuidance();
