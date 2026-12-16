"use strict";

const search = document.querySelector("#issue-search");
const nav = document.querySelector(".section-nav");
const noResults = document.querySelector(".no-results");
const searchStatus = document.querySelector("#search-status");

function normalizeText(text) {
    return text.toLocaleLowerCase("ru").replaceAll("ё", "е");
}

const checklist = [...document.querySelectorAll(".issue-section")].map((section) => {
    const link = nav.querySelector(`[data-section-link="${section.id}"]`);
    const heading = section.querySelector(".section-heading").textContent;
    const items = [...section.querySelectorAll(".issue-item")].map((element) => ({
        element,
        text: normalizeText([heading, element.id, element.dataset.check, element.textContent].join(" ")),
    }));
    return { section, link, items };
});

function filterChecklist() {
    const query = normalizeText(search.value).trim();
    const terms = query.split(/\s+/u);
    let matches = 0;
    for (const { section, link, items } of checklist) {
        let visible = 0;
        for (const { element, text } of items) {
            element.hidden = !terms.every((term) => text.includes(term));
            if (!element.hidden) visible++;
        }
        section.hidden = link.hidden = visible === 0;
        matches += visible;
    }
    nav.hidden = matches === 0;
    noResults.hidden = matches > 0;
    searchStatus.textContent = query ? `Найдено: ${matches}` : "Показаны все пункты";
}

search.addEventListener("input", filterChecklist);
search.closest(".search").hidden = false;
filterChecklist();
