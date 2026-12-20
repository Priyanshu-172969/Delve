/* ==========================================================================
   DELVE V2 Frontend Interactions (Vanilla JS, Zero Dependencies)
   Progressive enhancement: every form and route stays usable without JS.
   Respects prefers-reduced-motion: reduce.
   ========================================================================== */

(function () {
    "use strict";

    const prefersReducedMotion =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const hasFinePointer =
        window.matchMedia &&
        window.matchMedia("(pointer: fine)").matches;

    /* ----------------------------------------------------------------------
       1. Scroll-Triggered Reveals (React Bits AnimatedContent / FadeContent)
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
            { threshold: 0.1, rootMargin: "0px 0px -24px 0px" }
        );

        targets.forEach((el) => observer.observe(el));
    }

    /* ----------------------------------------------------------------------
       2. Spotlight Cards (React Bits SpotlightCard-JS-CSS adapted)
          Updates radial fill & masked 1px border glow on pointer + focus.
       ---------------------------------------------------------------------- */
    function initSpotlightCards() {
        const cards = document.querySelectorAll(".dlv-spot");
        if (!cards.length || prefersReducedMotion || !hasFinePointer) {
            return;
        }

        cards.forEach((card) => {
            card.addEventListener("pointermove", (event) => {
                const rect = card.getBoundingClientRect();
                const x = event.clientX - rect.left;
                const y = event.clientY - rect.top;
                card.style.setProperty("--dlv-mx", x.toFixed(1) + "px");
                card.style.setProperty("--dlv-my", y.toFixed(1) + "px");
            });

            card.addEventListener("focusin", (event) => {
                const rect = card.getBoundingClientRect();
                const box = event.target.getBoundingClientRect();
                const x = box.left + box.width / 2 - rect.left;
                const y = box.top + box.height / 2 - rect.top;
                card.style.setProperty("--dlv-mx", x.toFixed(1) + "px");
                card.style.setProperty("--dlv-my", y.toFixed(1) + "px");
            });
        });
    }

    /* ----------------------------------------------------------------------
       3. Subtle Magnetic CTA Pull (React Bits Magnet-JS-CSS adapted)
       ---------------------------------------------------------------------- */
    function initMagneticElements() {
        const items = document.querySelectorAll("[data-dlv-magnet]");
        if (!items.length || prefersReducedMotion || !hasFinePointer) {
            return;
        }

        const maxShift = 5;

        items.forEach((el) => {
            el.addEventListener("pointermove", (event) => {
                const rect = el.getBoundingClientRect();
                const dx = (event.clientX - (rect.left + rect.width / 2)) / (rect.width / 2);
                const dy = (event.clientY - (rect.top + rect.height / 2)) / (rect.height / 2);
                const x = Math.max(-1, Math.min(1, dx)) * maxShift;
                const y = Math.max(-1, Math.min(1, dy)) * maxShift;
                el.style.transform = `translate3d(${x.toFixed(2)}px, ${y.toFixed(2)}px, 0)`;
            });

            el.addEventListener("pointerleave", () => {
                el.style.transform = "";
            });
        });
    }

    /* ----------------------------------------------------------------------
       4. Password Visibility Toggles (Login & Register)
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

                const reveal = input.type === "password";
                input.type = reveal ? "text" : "password";
                btn.setAttribute("aria-pressed", String(reveal));
                btn.setAttribute("aria-label", reveal ? "Hide password" : "Show password");

                const eyeIcon = btn.querySelector(".dlv-icon-eye");
                const eyeOffIcon = btn.querySelector(".dlv-icon-eye-off");
                if (eyeIcon && eyeOffIcon) {
                    eyeIcon.classList.toggle("dlv-is-hidden", reveal);
                    eyeOffIcon.classList.toggle("dlv-is-hidden", !reveal);
                }
            });
        });
    }

    /* ----------------------------------------------------------------------
       5. Built-in Quiz Configuration Summary (create.html)
       ---------------------------------------------------------------------- */
    function initCreateQuizSummary() {
        const form = document.getElementById("dlv-create-form");
        if (!form) {
            return;
        }

        const categorySummary = document.getElementById("dlv-summary-category");
        const countSummary = document.getElementById("dlv-summary-count");
        const submitButton = document.getElementById("dlv-create-submit") || form.querySelector('button[type="submit"]');

        function updateSummaryAndReadiness() {
            const selectedCategory = form.querySelector('input[name="category"]:checked');
            const selectedCount = form.querySelector('input[name="question_count"]:checked');

            if (categorySummary) {
                categorySummary.textContent = selectedCategory
                    ? selectedCategory.value
                    : "Choose a subject";
            }

            if (countSummary) {
                countSummary.textContent = selectedCount
                    ? selectedCount.value + " Questions"
                    : "Choose length";
            }

            const isReady = Boolean(selectedCategory && selectedCount);
            if (submitButton) {
                submitButton.disabled = !isReady;
                if (isReady) {
                    submitButton.classList.remove("dlv-btn--paper-dark");
                    submitButton.classList.add("dlv-btn--primary");
                } else {
                    submitButton.classList.remove("dlv-btn--primary");
                    submitButton.classList.add("dlv-btn--paper-dark");
                }
            }
        }

        updateSummaryAndReadiness();
        form.addEventListener("change", updateSummaryAndReadiness);
    }

    /* ----------------------------------------------------------------------
       6. Document Upload Drag-and-Drop & Validation (document_upload.html)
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
            const selectedCount = form.querySelector('input[name="question_count"]:checked');
            if (docSummaryCount && selectedCount) {
                docSummaryCount.textContent = selectedCount.value + " Questions";
            }
        }

        function updateReadiness() {
            const selectedCount = form.querySelector('input[name="question_count"]:checked');
            const hasValidFile = Boolean(documentInput.files && documentInput.files.length > 0 && !fileError.textContent);
            const isReady = Boolean(selectedCount && hasValidFile);

            if (generateButton) {
                generateButton.disabled = !isReady;
                if (isReady) {
                    generateButton.classList.remove("dlv-btn--paper-dark");
                    generateButton.classList.add("dlv-btn--primary");
                } else {
                    generateButton.classList.remove("dlv-btn--primary");
                    generateButton.classList.add("dlv-btn--paper-dark");
                }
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
            updateReadiness();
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
                showError("That format isn't supported. Choose a PDF, DOCX, or TXT file.");
                updateReadiness();
                return;
            }

            if (file.size === 0) {
                resetFileSelection();
                showError("The selected document looks empty. Try another file.");
                updateReadiness();
                return;
            }

            if (file.size > maxFileSize) {
                resetFileSelection();
                showError("This file exceeds the 9 MB client-side upload limit.");
                updateReadiness();
                return;
            }

            if (fileName) {
                fileName.textContent = file.name;
            }
            if (fileSize) {
                fileSize.textContent = extension.toUpperCase() + " \u00B7 " + formatFileSize(file.size);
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
            updateReadiness();
        }

        updateDocSummary();
        updateReadiness();
        form.addEventListener("change", (event) => {
            if (event.target.name === "question_count") {
                updateDocSummary();
            }
            updateReadiness();
        });

        documentInput.addEventListener("change", function () {
            displaySelectedFile(this.files && this.files[0]);
        });

        if (browseButton) {
            browseButton.addEventListener("click", (event) => {
                event.preventDefault();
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
                window.setTimeout(() => {
                    generateButton.disabled = true;
                }, 0);
            }
        });
    }

    /* ----------------------------------------------------------------------
       7. Quiz Attempt Progress, Navigation & Submit Modal (attempt.html)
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
            form.querySelectorAll('input[type="radio"]:checked').forEach((input) => {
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
                footerSummary.textContent = count + " of " + totalQuestions + " answered";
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

                const card = document.querySelector('[data-question-card="' + key + '"]');
                if (card) {
                    card.classList.toggle("is-answered", isDone);
                }

                const navBtn = document.querySelector('[data-qnav-index="' + key + '"]');
                if (navBtn) {
                    navBtn.classList.toggle("is-answered", isDone);
                }

                const badge = document.querySelector('[data-question-status="' + key + '"]');
                if (badge) {
                    badge.textContent = isDone ? "Answered" : "Unanswered";
                    badge.classList.toggle("dlv-badge--paper-accent", isDone);
                    badge.classList.toggle("dlv-badge--paper-neutral", !isDone);
                }
            }
        }

        updateProgress();
        form.addEventListener("change", (event) => {
            if (event.target.matches('input[type="radio"]')) {
                updateProgress();
            }
        });

        if (modalEl && typeof window.bootstrap !== "undefined" && window.bootstrap.Modal) {
            const modalInstance = window.bootstrap.Modal.getOrCreateInstance(modalEl);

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
                            ? "You left " +
                              unansweredCount +
                              " " +
                              (unansweredCount === 1 ? "question" : "questions") +
                              " unanswered. That's allowed—submit whenever you're ready to review the explanations."
                            : "Every question has an answer selected. Ready to grade your session and view the explanations?";
                }

                modalInstance.show();
            });

            if (confirmBtn) {
                confirmBtn.addEventListener("click", () => {
                    if (bypassModal) {
                        return;
                    }
                    bypassModal = true;
                    confirmBtn.disabled = true;
                    confirmBtn.textContent = "Submitting\u2026";
                    form.submit();
                });
            }
        }
    }

    /* ----------------------------------------------------------------------
       8. Result Review Filters (result.html)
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
       9. Logout Confirmation Modal (base.html)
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
       10. Particle System (Landing Page Hero Background)
       ---------------------------------------------------------------------- */
    function initParticleSystem() {
        const container = document.getElementById("dlv-particles");
        if (!container) {
            return;
        }

        if (prefersReducedMotion) {
            return;
        }

        const particleCount = 30;
        const particles = [];

        for (let i = 0; i < particleCount; i++) {
            const particle = document.createElement("div");
            particle.className = "dlv-particle";
            
            const size = Math.random() * 3 + 1;
            const startX = Math.random() * 100;
            const startY = 100 + Math.random() * 20;
            const duration = 15000 + Math.random() * 20000;
            const delay = Math.random() * 5000;
            const driftX = (Math.random() - 0.5) * 30;
            
            particle.style.cssText = `
                width: ${size}px;
                height: ${size}px;
                left: ${startX}%;
                bottom: ${startY}%;
                background: radial-gradient(circle at 30% 30%, rgba(45, 212, 191, 0.6), rgba(52, 211, 153, 0.2) 70%, transparent);
                animation: dlv-particle-rise ${duration}ms ease-in ${delay}ms infinite;
                transform: translateX(${driftX}vw);
            `;
            
            container.appendChild(particle);
            particles.push(particle);
        }
    }

    document.addEventListener("DOMContentLoaded", () => {
        initScrollReveals();
        initSpotlightCards();
        initMagneticElements();
        initPasswordToggles();
        initCreateQuizSummary();
        initDocumentUpload();
        initQuizAttempt();
        initResultFilters();
        initLogoutModal();
        initParticleSystem();
    });
})();
