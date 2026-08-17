/*
=========================================================
JOB RECOMMENDATION SYSTEM
Common JavaScript
=========================================================
*/


/* =====================================================
   SEARCH FORM
   ===================================================== */

function submitJobSearch() {

    const keywordInput = document.getElementById("jobKeyword");
    const locationInput = document.getElementById("jobLocation");

    const keyword = keywordInput
        ? keywordInput.value.trim()
        : "";

    const location = locationInput
        ? locationInput.value.trim()
        : "";

    const params = new URLSearchParams();

    if (keyword) {
        params.append("keyword", keyword);
    }

    if (location) {
        params.append("location", location);
    }

    window.location.href =
        "/job_search?" + params.toString();
}


/* =====================================================
   ENTER KEY SEARCH
   ===================================================== */

function enableSearchOnEnter() {

    const keywordInput =
        document.getElementById("jobKeyword");

    const locationInput =
        document.getElementById("jobLocation");

    const inputs = [
        keywordInput,
        locationInput
    ];

    inputs.forEach(function (input) {

        if (!input) {
            return;
        }

        input.addEventListener(
            "keydown",
            function (event) {

                if (event.key === "Enter") {

                    event.preventDefault();

                    submitJobSearch();
                }
            }
        );
    });
}


/* =====================================================
   JOB CARD FILTER
   ===================================================== */

function filterJobCards() {

    const searchInput =
        document.getElementById("jobFilter");

    const jobCards =
        document.querySelectorAll(".job-card");

    if (!searchInput) {
        return;
    }

    const searchText =
        searchInput.value.toLowerCase().trim();

    jobCards.forEach(function (card) {

        const cardText =
            card.textContent.toLowerCase();

        if (cardText.includes(searchText)) {

            card.style.display = "";

        } else {

            card.style.display = "none";
        }
    });
}


/* =====================================================
   MATCH SCORE COLOR CLASS
   ===================================================== */

function getMatchScoreClass(score) {

    score = Number(score);

    if (score >= 80) {
        return "excellent";
    }

    if (score >= 60) {
        return "good";
    }

    if (score >= 40) {
        return "moderate";
    }

    return "low";
}


/* =====================================================
   MATCH SCORE DISPLAY
   ===================================================== */

function displayMatchScore(elementId, score) {

    const element =
        document.getElementById(elementId);

    if (!element) {
        return;
    }

    const numericScore =
        Number(score) || 0;

    element.textContent =
        numericScore.toFixed(2) + "%";

    element.dataset.score =
        numericScore;
}


/* =====================================================
   SHOW / HIDE EXPLANATION
   ===================================================== */

function toggleExplanation(elementId) {

    const element =
        document.getElementById(elementId);

    if (!element) {
        return;
    }

    if (
        element.style.display === "none" ||
        element.style.display === ""
    ) {

        element.style.display = "block";

    } else {

        element.style.display = "none";
    }
}


/* =====================================================
   CONFIRM EXTERNAL JOB LINK
   ===================================================== */

function openJobLink(url) {

    if (!url) {
        return;
    }

    window.open(
        url,
        "_blank",
        "noopener,noreferrer"
    );
}


/* =====================================================
   PAGE INITIALIZATION
   ===================================================== */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        enableSearchOnEnter();

        const filterInput =
            document.getElementById("jobFilter");

        if (filterInput) {

            filterInput.addEventListener(
                "input",
                filterJobCards
            );
        }
    }
);