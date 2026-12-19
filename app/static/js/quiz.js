/* ==========================================================================
   DELVE Frontend Interactions (Vanilla JS, Zero Dependencies)
   Progressive enhancement: every form and workflow stays usable without JS.
   Respects prefers-reduced-motion: reduce.
   ========================================================================== */

(function () {
    "use strict";

    const prefersReducedMotion =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    /* ----------------------------------------------------------------------
       1. Scroll-triggered Reveals (React Bits FadeContent-JS-CSS adapted)
       ---------------------------------------------------------------------- */
    function initScrollReveals() {
        const targets = document.querySelectorAll("[data-dlv-reveal]");
        if (!targets.length) {
            return;
        }

        if (prefersReducedMotion || !("IntersectionObserver" in window)) {
            targets.forEach((el) => el.classList.add("is-visible"));
            return;
        }

        document.documentElement.classList.add("dlv-js");

        const observer = new IntersectionObserver(
            (entries, obs) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        obs.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.12, rootMargin: "0px 0px -24px 0px" }
        );

        targets.forEach((el) => observer.observe(el));
    }

    /* ----------------------------------------------------------------------
       2. Spotlight Cards (React Bits SpotlightCard-JS-CSS adapted)
       ---------------------------------------------------------------------- */
    function initSpotlightCards() {
        const cards = document.querySelectorAll(".dlv-spotlight");
        if (!cards.length || prefersReducedMotion) {
            return;
        }

        const hasFinePointer =
            window.matchMedia && window.matchMedia("(pointer: fine)").matches;
        if (!hasFinePointer) {
            return;
        }

        cards.forEach((card) => {
            card.addEventListener("pointermove", (event) => {
                const rect = card.getBoundingClientRect();
                const x = event.clientX - rect.left;
                const y = event.clientY - rect.top;
                card.style.setProperty("--dlv-mx", x + "px");
                card.style.setProperty("--dlv-my", y + "px");
            });
        });
    }

    /* ----------------------------------------------------------------------
       3. Password Visibility Toggles (Login & Register)
       ---------------------------------------------------------------------- */
    function initPasswordToggles() {
        const buttons = document.querySelectorAll("[data-dlv-toggle-password]");
        if (!buttons.length) {
            return;
        }

        buttons.forEach((btn) => {
            btn.addEventListener("click", () => {
                const targetId = btn.getAttribute("data-dlv-toggle-password");
                const input = targetId ? document.getElementById(targetId) : null;
                if (!input) {
                    return;
                }

                const isHidden = input.type === "password";
                input.type = isHidden ? "text" : "password";
                btn.setAttribute("aria-pressed", String(isHidden));
                btn.setAttribute(
                    "aria-label",
                    isHidden ? "Hide password" : "Show password"
                );

                const eyeIcon = btn.querySelector(".dlv-icon-eye");
                const eyeOffIcon = btn.querySelector(".dlv-icon-eye-off");
                if (eyeIcon && eyeOffIcon) {
                    eyeIcon.classList.toggle("dlv-is-hidden", isHidden);
                    eyeOffIcon.classList.toggle("dlv-is-hidden", !isHidden);
                }
            });
        });
    }

    /* ----------------------------------------------------------------------
       4. Built-in Quiz Configuration Summary (create.html)
       ---------------------------------------------------------------------- */
    function initCreateQuizSummary() {
        const form = document.getElementById("dlv-create-form");
        if (!form) {
            return;
        }

        const categorySummary = document.getElementById("dlv-summary-category");
        const countSummary = document.getElementById("dlv-summary-count");

        function updateSummary() {
            const selectedCategory = form.querySelector(
                'input[name="category"]:checked'
            );
            const selectedCount = form.querySelector(
                'input[name="question_count"]:checked'
            );

            if (categorySummary) {
                categorySummary.textContent = selectedCategory
                    ? selectedCategory.value
                    : "Not selected";
            }

            if (countSummary) {
                countSummary.textContent = selectedCount
                    ? selectedCount.value + " Questions"
                    : "Not selected";
            }
        }

        updateSummary();
        form.addEventListener("change", updateSummary);
    }

    /* ----------------------------------------------------------------------
       5. Document Upload Drag-and-Drop & Validation (document_upload.html)
       ---------------------------------------------------------------------- */
    function initDocumentUpload() {
        const form = document.getElementById("upload-form");
        const documentInput = document.getElementById("document");
        const uploadZone = document.getElementById("upload-zone");
        const filePreview = document.getElementById("file-preview");
        const fileName = document.getElementById("file-name");
        const fileSize = document.getElementById("file-size");
        const fileExtension = document.getElementById("file-extension");
        const fileError = document.getElementById("file-error");
        const generateButton = document.getElementById("generate-button");
        const browseButton = document.getElementById("browse-button");
        const changeButton = document.getElementById("change-file");
        const removeButton = document.getElementById("remove-file");
        const docSummaryCount = document.getElementById("dlv-doc-summary-count");
        const docSummaryFile = document.getElementById("dlv-doc-summary-file");

        if (!form || !documentInput || !uploadZone || !filePreview) {
            return;
        }

        const allowedExtensions = ["pdf", "docx", "txt"];
        const maxFileSize = 9 * 1024 * 1024; // 9 MB client-side check

        function formatFileSize(bytes) {
            if (bytes < 1024 * 1024) {
                return (bytes / 1024).toFixed(1) + " KB";
            }
            return (bytes / (1024 * 1024)).toFixed(2) + " MB";
        }

        function showError(message) {
            if (!fileError) {
                return;
            }
            fileError.textContent = message;
            fileError.classList.toggle("dlv-is-hidden", !message);
        }

        function updateDocSummary() {
            const selectedCount = form.querySelector(
                'input[name="question_count"]:checked'
            );
            if (docSummaryCount && selectedCount) {
                docSummaryCount.textContent = selectedCount.value + " Questions";
            }
        }

        function resetFileSelection() {
            documentInput.value = "";
            uploadZone.classList.remove("dlv-is-hidden");
            filePreview.classList.add("dlv-is-hidden");
            if (docSummaryFile) {
                docSummaryFile.textContent = "None selected";
                docSummaryFile.title = "";
            }
            showError("");
        }

        function displaySelectedFile(file) {
            showError("");
            if (!file) {
                resetFileSelection();
                return;
            }

            const parts = file.name.split(".");
            const extension = parts.length > 1 ? parts.pop().toLowerCase() : "";

            if (!allowedExtensions.includes(extension)) {
                resetFileSelection();
                showError("Unsupported format. Please select a PDF, DOCX, or TXT file.");
                return;
            }

            if (file.size === 0) {
                resetFileSelection();
                showError("The selected document appears to be empty.");
                return;
            }

            if (file.size > maxFileSize) {
                resetFileSelection();
                showError("File exceeds the 9 MB client-side upload limit.");
                return;
            }

            if (fileName) {
                fileName.textContent = file.name;
            }
            if (fileSize) {
                fileSize.textContent =
                    extension.toUpperCase() + " \u00B7 " + formatFileSize(file.size);
            }
            if (fileExtension) {
                fileExtension.textContent = extension.toUpperCase();
            }
            if (docSummaryFile) {
                docSummaryFile.textContent = file.name;
                docSummaryFile.title = file.name;
            }

            uploadZone.classList.add("dlv-is-hidden");
            filePreview.classList.remove("dlv-is-hidden");
        }

        updateDocSummary();
        form.addEventListener("change", (event) => {
            if (event.target.name === "question_count") {
                updateDocSummary();
            }
        });

        documentInput.addEventListener("change", function () {
            displaySelectedFile(this.files && this.files[0]);
        });

        if (browseButton) {
            browseButton.addEventListener("click", (event) => {
                event.stopPropagation();
                documentInput.click();
            });
        }

        uploadZone.addEventListener("click", (event) => {
            if (event.target !== browseButton) {
                documentInput.click();
            }
        });

        uploadZone.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                documentInput.click();
            }
        });

        if (changeButton) {
            changeButton.addEventListener("click", () => documentInput.click());
        }

        if (removeButton) {
            removeButton.addEventListener("click", () => {
                resetFileSelection();
                uploadZone.focus();
            });
        }

        uploadZone.addEventListener("dragover", (event) => {
            event.preventDefault();
            uploadZone.classList.add("is-drag-over");
        });

        uploadZone.addEventListener("dragleave", (event) => {
            event.preventDefault();
            if (!uploadZone.contains(event.relatedTarget)) {
                uploadZone.classList.remove("is-drag-over");
            }
        });

        uploadZone.addEventListener("drop", (event) => {
            event.preventDefault();
            uploadZone.classList.remove("is-drag-over");

            const files = event.dataTransfer && event.dataTransfer.files;
            if (!files || files.length === 0) {
                return;
            }

            if (typeof DataTransfer !== "undefined") {
                const transfer = new DataTransfer();
                transfer.items.add(files[0]);
                documentInput.files = transfer.files;
            }

            displaySelectedFile(files[0]);
        });

        form.addEventListener("submit", (event) => {
            if (!documentInput.files || !documentInput.files.length) {
                event.preventDefault();
                showError("Please select a PDF, DOCX, or TXT document first.");
                uploadZone.focus();
                return;
            }

            if (generateButton && !generateButton.dataset.submitting) {
                generateButton.dataset.submitting = "true";
                generateButton.setAttribute("aria-busy", "true");
                const label = generateButton.querySelector(".dlv-btn-label");
                const arrow = generateButton.querySelector(".dlv-btn-arrow");
                const spinner = generateButton.querySelector(".dlv-spinner");
                if (label) {
                    label.textContent = "Generating Quiz\u2026";
                }
                if (arrow) {
                    arrow.classList.add("dlv-is-hidden");
                }
                if (spinner) {
                    spinner.classList.remove("dlv-is-hidden");
                }
                // Delay pointer lock slightly so native POST is never interrupted
                window.setTimeout(() => {
                    generateButton.disabled = true;
                }, 0);
            }
        });
    }

    /* ----------------------------------------------------------------------
       6. Quiz Attempt Progress, Navigation & Submit Modal (attempt.html)
       ---------------------------------------------------------------------- */
    function initQuizAttempt() {
        const form = document.getElementById("dlv-attempt-form");
        if (!form) {
            return;
        }

        const totalQuestions = Number(form.getAttribute("data-total-questions")) || 0;
        const counterEl = document.getElementById("dlv-answered-counter");
        const footerSummary = document.getElementById("dlv-footer-summary");
        const progressBar = document.getElementById("dlv-progress-bar");
        const progressFill = document.getElementById("dlv-progress-fill");
        const modalEl = document.getElementById("dlvSubmitModal");
        const modalAnswered = document.getElementById("dlv-modal-answered");
        const modalUnanswered = document.getElementById("dlv-modal-unanswered");
        const modalBodyText = document.getElementById("dlv-modal-body-text");
        const confirmBtn = document.getElementById("dlv-confirm-submit");

        let bypassModal = false;

        function getAnsweredIndices() {
            const answered = new Set();
            const checked = form.querySelectorAll('input[type="radio"]:checked');
            checked.forEach((input) => {
                const idx = input.getAttribute("data-question-index");
                if (idx) {
                    answered.add(idx);
                }
            });
            return answered;
        }

        function updateProgress() {
            const answeredSet = getAnsweredIndices();
            const count = answeredSet.size;
            const pct = totalQuestions > 0 ? Math.round((count / totalQuestions) * 100) : 0;

            if (counterEl) {
                counterEl.textContent = count + " / " + totalQuestions + " answered";
            }
            if (footerSummary) {
                footerSummary.textContent =
                    count + " of " + totalQuestions + " questions answered";
            }
            if (progressFill) {
                progressFill.style.width = pct + "%";
            }
            if (progressBar) {
                progressBar.setAttribute("aria-valuenow", String(count));
            }

            for (let i = 1; i <= totalQuestions; i++) {
                const key = String(i);
                const isDone = answeredSet.has(key);

                const card = document.querySelector(
                    '[data-question-card="' + key + '"]'
                );
                if (card) {
                    card.classList.toggle("is-answered", isDone);
                }

                const navBtn = document.querySelector(
                    '[data-qnav-index="' + key + '"]'
                );
                if (navBtn) {
                    navBtn.classList.toggle("is-answered", isDone);
                }

                const badge = document.querySelector(
                    '[data-question-status="' + key + '"]'
                );
                if (badge) {
                    badge.textContent = isDone ? "Answered" : "Unanswered";
                    badge.classList.toggle("dlv-badge--brand", isDone);
                    badge.classList.toggle("dlv-badge--neutral", !isDone);
                }
            }
        }

        updateProgress();
        form.addEventListener("change", (event) => {
            if (event.target.matches('input[type="radio"]')) {
                updateProgress();
            }
        });

        // Confirmation modal (only when Bootstrap modal API is present)
        if (modalEl && typeof window.bootstrap !== "undefined" && window.bootstrap.Modal) {
            const modalInstance = new window.bootstrap.Modal(modalEl);

            form.addEventListener("submit", (event) => {
                if (bypassModal) {
                    return;
                }
                event.preventDefault();

                const answeredCount = getAnsweredIndices().size;
                const unansweredCount = Math.max(totalQuestions - answeredCount, 0);

                if (modalAnswered) {
                    modalAnswered.textContent = String(answeredCount);
                }
                if (modalUnanswered) {
                    modalUnanswered.textContent = String(unansweredCount);
                }
                if (modalBodyText) {
                    modalBodyText.textContent =
                        unansweredCount > 0
                            ? "You have " +
                              unansweredCount +
                              " unanswered " +
                              (unansweredCount === 1 ? "question" : "questions") +
                              ". Unanswered questions are permitted and will be marked as not answered."
                            : "All questions are answered. Once submitted, your quiz will be graded and explanations will appear.";
                }

                modalInstance.show();
            });

            if (confirmBtn) {
                confirmBtn.addEventListener("click", () => {
                    bypassModal = true;
                    confirmBtn.disabled = true;
                    confirmBtn.textContent = "Submitting\u2026";
                    form.submit();
                });
            }
        }
    }

    /* ----------------------------------------------------------------------
       7. Result Review Filters (result.html)
       ---------------------------------------------------------------------- */
    function initResultFilters() {
        const filterBar = document.getElementById("dlv-result-filters");
        const reviewList = document.getElementById("dlv-review-list");
        const emptyNotice = document.getElementById("dlv-filter-empty");
        if (!filterBar || !reviewList) {
            return;
        }

        const buttons = filterBar.querySelectorAll("[data-filter]");
        const items = reviewList.querySelectorAll("[data-review-item]");

        buttons.forEach((btn) => {
            btn.addEventListener("click", () => {
                const filter = btn.getAttribute("data-filter") || "all";

                buttons.forEach((b) => {
                    const active = b === btn;
                    b.classList.toggle("is-active", active);
                    b.setAttribute("aria-pressed", String(active));
                });

                let visibleCount = 0;
                items.forEach((item) => {
                    const status = item.getAttribute("data-status");
                    const match = filter === "all" || status === filter;
                    item.classList.toggle("dlv-is-hidden", !match);
                    if (match) {
                        visibleCount += 1;
                    }
                });

                if (emptyNotice) {
                    emptyNotice.classList.toggle("dlv-is-hidden", visibleCount > 0);
                }
            });
        });
    }

    /* ----------------------------------------------------------------------
       8. Logout Confirmation Modal (base.html)
       ---------------------------------------------------------------------- */
    function initLogoutModal() {
        const form = document.getElementById("dlv-logout-form");
        const trigger = document.getElementById("dlv-logout-trigger");
        const modalEl = document.getElementById("dlvLogoutModal");
        const cancelBtn = document.getElementById("dlv-logout-cancel");
        const confirmBtn = document.getElementById("dlv-logout-confirm");

        if (!form || !modalEl || !confirmBtn) {
            return;
        }

        if (typeof window.bootstrap === "undefined" || !window.bootstrap.Modal) {
            return;
        }

        const modalInstance = window.bootstrap.Modal.getOrCreateInstance(modalEl);
        let bypassModal = false;

        form.addEventListener("submit", (event) => {
            if (bypassModal) {
                return;
            }
            event.preventDefault();
            modalInstance.show();
        });

        modalEl.addEventListener("shown.bs.modal", () => {
            // Focus the safe default action when opened
            if (cancelBtn) {
                cancelBtn.focus();
            }
        });

        modalEl.addEventListener("hidden.bs.modal", () => {
            if (!bypassModal && trigger) {
                trigger.focus();
            }
        });

        confirmBtn.addEventListener("click", () => {
            if (bypassModal) {
                return;
            }
            bypassModal = true;
            confirmBtn.disabled = true;
            confirmBtn.textContent = "Signing out\u2026";
            if (cancelBtn) {
                cancelBtn.disabled = true;
            }
            form.submit();
        });
    }

    /* ----------------------------------------------------------------------
       Initialize All Modules on DOM Ready
       ---------------------------------------------------------------------- */
    document.addEventListener("DOMContentLoaded", () => {
        initScrollReveals();
        initSpotlightCards();
        initPasswordToggles();
        initCreateQuizSummary();
        initDocumentUpload();
        initQuizAttempt();
        initResultFilters();
        initLogoutModal();
    });
})();
