/* ==========================================================================
   DELVE Frontend Interactions (Vanilla JS, Zero Dependencies)
   Progressive enhancement: every form and route stays usable without JS.
   Respects prefers-reduced-motion: reduce and (pointer: fine).
   ========================================================================== */

(function () {
    "use strict";

    const reducedMotionQuery =
        window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
    const finePointerQuery =
        window.matchMedia ? window.matchMedia("(pointer: fine)") : null;

    function prefersReducedMotion() {
        return Boolean(reducedMotionQuery && reducedMotionQuery.matches);
    }

    function hasFinePointer() {
        return Boolean(finePointerQuery && finePointerQuery.matches);
    }

    /* ----------------------------------------------------------------------
       1. Scroll-Triggered Reveals
       ---------------------------------------------------------------------- */
    function initScrollReveals() {
        const targets = document.querySelectorAll("[data-dlv-reveal]");
        if (!targets.length) {
            return;
        }

        if (prefersReducedMotion() || !("IntersectionObserver" in window)) {
            targets.forEach((el) => el.classList.add("is-visible"));
            return;
        }

        const observer = new IntersectionObserver(
            (entries, obs) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        entry.target.classList.add("is-visible");
                        obs.unobserve(entry.target);
                    }
                });
            },
            { threshold: 0.08, rootMargin: "0px 0px -24px 0px" }
        );

        targets.forEach((el) => observer.observe(el));
    }

    /* ----------------------------------------------------------------------
       2. Interactive Cards: Spotlight + Restrained Pointer Tilt
          Adapted from React Bits SpotlightCard-JS-CSS & TiltedCard-JS-CSS.
          Max tilt is intentionally calm (1.4 deg) for an educational studio.
       ---------------------------------------------------------------------- */
    function initInteractiveCards() {
        const cards = document.querySelectorAll(".dlv-spot");
        if (!cards.length || prefersReducedMotion() || !hasFinePointer()) {
            return;
        }

        const maxTilt = 1.4;

        cards.forEach((card) => {
            const enableTilt = card.hasAttribute("data-dlv-tilt");

            card.addEventListener("pointermove", (event) => {
                const rect = card.getBoundingClientRect();
                const x = event.clientX - rect.left;
                const y = event.clientY - rect.top;

                card.style.setProperty("--dlv-mx", x.toFixed(1) + "px");
                card.style.setProperty("--dlv-my", y.toFixed(1) + "px");

                if (enableTilt && rect.width > 0 && rect.height > 0) {
                    const nx = (x / rect.width - 0.5) * 2;
                    const ny = (y / rect.height - 0.5) * 2;
                    const rx = (-ny * maxTilt).toFixed(2);
                    const ry = (nx * maxTilt).toFixed(2);
                    card.style.setProperty("--dlv-rx", rx + "deg");
                    card.style.setProperty("--dlv-ry", ry + "deg");
                }
            });

            card.addEventListener("pointerleave", () => {
                if (enableTilt) {
                    card.style.setProperty("--dlv-rx", "0deg");
                    card.style.setProperty("--dlv-ry", "0deg");
                }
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
       3. Subtle Magnetic Primary CTA Pull (adapted from Magnet-JS-CSS)
       ---------------------------------------------------------------------- */
    function initMagneticElements() {
        const items = document.querySelectorAll("[data-dlv-magnet]");
        if (!items.length || prefersReducedMotion() || !hasFinePointer()) {
            return;
        }

        // Use the individual CSS `translate` property so it composes with any
        // existing `transform` used for positioning, hover lift, or active scale.
        if (
            typeof CSS === "undefined" ||
            typeof CSS.supports !== "function" ||
            !CSS.supports("translate", "0px")
        ) {
            return;
        }

        const maxShift = 4;

        items.forEach((el) => {
            el.addEventListener("pointermove", (event) => {
                const rect = el.getBoundingClientRect();
                if (!rect.width || !rect.height) {
                    return;
                }
                const dx = (event.clientX - (rect.left + rect.width / 2)) / (rect.width / 2);
                const dy = (event.clientY - (rect.top + rect.height / 2)) / (rect.height / 2);
                const x = Math.max(-1, Math.min(1, dx)) * maxShift;
                const y = Math.max(-1, Math.min(1, dy)) * maxShift;
                el.style.translate = `${x.toFixed(2)}px ${y.toFixed(2)}px`;
            });

            el.addEventListener("pointerleave", () => {
                el.style.translate = "";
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
       5. Built-in Quiz Configuration Readiness, Summary & Confirm Modal
       ---------------------------------------------------------------------- */
    function initCreateQuizSummary() {
        const form = document.getElementById("dlv-create-form");
        if (!form) {
            return;
        }

        const categorySummary = document.getElementById("dlv-summary-category");
        const countSummary = document.getElementById("dlv-summary-count");
        const submitButton = document.getElementById("dlv-create-submit") || form.querySelector('button[type="submit"]');
        const hintEl = document.getElementById("dlv-create-hint");

        const modalEl = document.getElementById("dlvCreateConfirmModal");
        const modalClose = document.getElementById("dlv-create-modal-close");
        const modalCancel = document.getElementById("dlv-create-modal-cancel");
        const modalConfirm = document.getElementById("dlv-create-modal-confirm");
        const modalFooter = document.getElementById("dlv-create-modal-footer");
        const modalTitle = document.getElementById("dlvCreateConfirmTitle");
        const confirmView = document.getElementById("dlv-create-confirm-view");
        const pendingView = document.getElementById("dlv-create-pending-view");
        const modalCat = document.getElementById("dlv-create-modal-category");
        const modalCount = document.getElementById("dlv-create-modal-count");
        const modalCatInline = document.getElementById("dlv-create-modal-category-inline");
        const modalCountInline = document.getElementById("dlv-create-modal-count-inline");

        let isSubmitting = false;
        let confirmedBypass = false;

        function updateSummaryAndReadiness() {
            const selectedCategory = form.querySelector('input[name="category"]:checked');
            const selectedCount = form.querySelector('input[name="question_count"]:checked');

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

            const isReady = Boolean(selectedCategory && selectedCount);
            if (submitButton) {
                submitButton.disabled = !isReady || isSubmitting;
                submitButton.classList.toggle("dlv-btn--primary", isReady);
                submitButton.classList.toggle("dlv-btn--inactive", !isReady);
            }

            if (hintEl) {
                hintEl.classList.toggle("is-ready", isReady);
                if (isSubmitting) {
                    hintEl.textContent = "Starting your quiz\u2026";
                } else if (isReady) {
                    hintEl.textContent = "Ready to start your session.";
                } else if (!selectedCategory && !selectedCount) {
                    hintEl.textContent = "Select a subject and question count to start.";
                } else if (!selectedCategory) {
                    hintEl.textContent = "Select a subject to enable Start session.";
                } else {
                    hintEl.textContent = "Select a question count to enable Start session.";
                }
            }
        }

        function resetModalState() {
            isSubmitting = false;
            confirmedBypass = false;
            if (modalTitle) {
                modalTitle.textContent = "Ready to begin your quiz?";
            }
            if (confirmView) {
                confirmView.classList.remove("dlv-is-hidden");
            }
            if (pendingView) {
                pendingView.classList.add("dlv-is-hidden");
            }
            if (modalFooter) {
                modalFooter.classList.remove("dlv-is-hidden");
            }
            if (modalClose) {
                modalClose.classList.remove("dlv-is-hidden");
            }
            if (modalCancel) {
                modalCancel.disabled = false;
            }
            if (modalConfirm) {
                modalConfirm.disabled = false;
                modalConfirm.textContent = "Start Quiz";
            }
            updateSummaryAndReadiness();
        }

        updateSummaryAndReadiness();
        form.addEventListener("change", updateSummaryAndReadiness);

        if (modalEl && typeof window.bootstrap !== "undefined" && window.bootstrap.Modal) {
            const modalInstance = window.bootstrap.Modal.getOrCreateInstance(modalEl);

            bindModalFocusTrap(
                modalEl,
                () => (isSubmitting ? null : submitButton),
                modalCancel,
                () => [
                    document.querySelector(".dlv-skip-link"),
                    document.querySelector(".dlv-header"),
                    form.closest("section") || document.querySelector(".dlv-section"),
                    document.querySelector(".dlv-footer"),
                ]
            );

            modalEl.addEventListener("hide.bs.modal", (event) => {
                if (isSubmitting) {
                    event.preventDefault();
                }
            });

            form.addEventListener("submit", (event) => {
                if (confirmedBypass) {
                    return;
                }
                const selectedCategory = form.querySelector('input[name="category"]:checked');
                const selectedCount = form.querySelector('input[name="question_count"]:checked');
                if (!selectedCategory || !selectedCount) {
                    event.preventDefault();
                    updateSummaryAndReadiness();
                    return;
                }

                event.preventDefault();
                resetModalState();
                if (modalCat) {
                    modalCat.textContent = selectedCategory.value;
                }
                if (modalCatInline) {
                    modalCatInline.textContent = selectedCategory.value;
                }
                if (modalCount) {
                    modalCount.textContent = selectedCount.value + " Questions";
                }
                if (modalCountInline) {
                    modalCountInline.textContent = selectedCount.value;
                }
                modalInstance.show();
            });

            if (modalConfirm) {
                modalConfirm.addEventListener("click", () => {
                    if (isSubmitting) {
                        return;
                    }
                    isSubmitting = true;
                    confirmedBypass = true;
                    if (modalTitle) {
                        modalTitle.textContent = "Starting your quiz\u2026";
                    }
                    if (confirmView) {
                        confirmView.classList.add("dlv-is-hidden");
                    }
                    if (pendingView) {
                        pendingView.classList.remove("dlv-is-hidden");
                    }
                    if (modalFooter) {
                        modalFooter.classList.add("dlv-is-hidden");
                    }
                    if (modalClose) {
                        modalClose.classList.add("dlv-is-hidden");
                    }
                    if (modalCancel) {
                        modalCancel.disabled = true;
                    }
                    modalConfirm.disabled = true;
                    updateSummaryAndReadiness();
                    form.submit();
                });
            }

            window.addEventListener("pageshow", (event) => {
                if (event.persisted) {
                    resetModalState();
                    modalInstance.hide();
                }
            });
        }
    }

    /* ----------------------------------------------------------------------
       6. Document Upload Drag-and-Drop, Readiness & Loading (document_upload.html)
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
        const fileErrorText = document.getElementById("file-error-text");
        const generateButton = document.getElementById("generate-button");
        const browseButton = document.getElementById("browse-button");
        const changeButton = document.getElementById("change-file");
        const removeButton = document.getElementById("remove-file");
        const docSummaryCount = document.getElementById("dlv-doc-summary-count");
        const docSummaryFile = document.getElementById("dlv-doc-summary-file");
        const docSummaryFormat = document.getElementById("dlv-doc-summary-format");
        const docHint = document.getElementById("dlv-doc-hint");

        const modalEl = document.getElementById("dlvUploadConfirmModal");
        const modalClose = document.getElementById("dlv-upload-modal-close");
        const modalCancel = document.getElementById("dlv-upload-modal-cancel");
        const modalConfirm = document.getElementById("dlv-upload-modal-confirm");
        const modalFooter = document.getElementById("dlv-upload-modal-footer");
        const modalTitle = document.getElementById("dlvUploadConfirmTitle");
        const confirmView = document.getElementById("dlv-upload-confirm-view");
        const pendingView = document.getElementById("dlv-upload-pending-view");
        const modalFile = document.getElementById("dlv-upload-modal-file");
        const modalFormat = document.getElementById("dlv-upload-modal-format");
        const modalCount = document.getElementById("dlv-upload-modal-count");
        const pendingFile = document.getElementById("dlv-upload-pending-file");

        if (!form || !documentInput || !uploadZone || !filePreview) {
            return;
        }

        const allowedExtensions = ["pdf", "docx", "txt"];
        const maxFileSize = 9 * 1024 * 1024;
        let currentErrorMessage = "";
        let isValidatingFile = false;
        let isSubmitting = false;
        let confirmedBypass = false;

        function formatFileSize(bytes) {
            if (bytes < 1024) {
                return "< 1 KB";
            }
            if (bytes < 1024 * 1024) {
                return (bytes / 1024).toFixed(1) + " KB";
            }
            return (bytes / (1024 * 1024)).toFixed(2) + " MB";
        }

        function pulseElement(el) {
            if (!el || prefersReducedMotion()) {
                return;
            }
            el.classList.remove("dlv-pulse-once");
            void el.offsetWidth;
            el.classList.add("dlv-pulse-once");
        }

        function showError(message) {
            currentErrorMessage = message || "";
            if (!fileError) {
                return;
            }
            if (fileErrorText) {
                fileErrorText.textContent = currentErrorMessage;
            } else {
                fileError.textContent = currentErrorMessage;
            }
            fileError.classList.toggle("dlv-is-hidden", !currentErrorMessage);
        }

        function updateDocSummary() {
            const selectedCount = form.querySelector('input[name="question_count"]:checked');
            if (docSummaryCount && selectedCount) {
                docSummaryCount.textContent = selectedCount.value + " Questions";
            }
        }

        function updateReadiness() {
            const selectedCount = form.querySelector('input[name="question_count"]:checked');
            const hasAttachedFile = Boolean(documentInput.files && documentInput.files.length > 0);
            const isReady = Boolean(selectedCount && hasAttachedFile && !currentErrorMessage && !isValidatingFile);

            if (generateButton) {
                generateButton.disabled = !isReady;
                generateButton.classList.toggle("dlv-btn--primary", isReady);
                generateButton.classList.toggle("dlv-btn--inactive", !isReady);
            }

            if (docHint) {
                docHint.classList.toggle("is-ready", isReady);
                if (isValidatingFile) {
                    docHint.textContent = "Checking PDF file\u2026";
                } else if (isReady) {
                    docHint.textContent = "Ready to prepare your quiz.";
                } else if (!selectedCount) {
                    docHint.textContent = "Select a question count to continue.";
                } else {
                    docHint.textContent = "Select a PDF, DOCX or TXT document to continue.";
                }
            }
        }

        function resetFileSelection(keepError) {
            isValidatingFile = false;
            documentInput.value = "";
            uploadZone.classList.remove("dlv-is-hidden");
            filePreview.classList.add("dlv-is-hidden");
            if (docSummaryFile) {
                docSummaryFile.textContent = "None selected";
                docSummaryFile.title = "";
            }
            if (docSummaryFormat) {
                docSummaryFormat.textContent = "Not selected";
            }
            if (!keepError) {
                showError("");
            }
            updateReadiness();
        }

        function resetLoadingState() {
            isSubmitting = false;
            confirmedBypass = false;
            if (modalTitle) {
                modalTitle.textContent = "Ready to create your quiz?";
            }
            if (confirmView) {
                confirmView.classList.remove("dlv-is-hidden");
            }
            if (pendingView) {
                pendingView.classList.add("dlv-is-hidden");
            }
            if (modalFooter) {
                modalFooter.classList.remove("dlv-is-hidden");
            }
            if (modalClose) {
                modalClose.classList.remove("dlv-is-hidden");
            }
            if (modalCancel) {
                modalCancel.disabled = false;
            }
            if (modalConfirm) {
                modalConfirm.disabled = false;
                modalConfirm.textContent = "Generate Quiz";
            }
            if (changeButton) {
                changeButton.disabled = false;
            }
            if (removeButton) {
                removeButton.disabled = false;
            }
            if (generateButton) {
                delete generateButton.dataset.submitting;
                generateButton.removeAttribute("aria-busy");
                const label = generateButton.querySelector(".dlv-btn-label");
                const arrow = generateButton.querySelector(".dlv-btn-arrow");
                const spinner = generateButton.querySelector(".dlv-spinner");
                if (label) {
                    label.textContent = "Generate Quiz";
                }
                if (arrow) {
                    arrow.classList.remove("dlv-is-hidden");
                }
                if (spinner) {
                    spinner.classList.add("dlv-is-hidden");
                }
            }
            updateReadiness();
        }

        async function displaySelectedFile(file) {
            isValidatingFile = false;
            showError("");

            // Only show a selected preview if the underlying form input genuinely holds the file.
            if (!file || !documentInput.files || documentInput.files.length === 0) {
                resetFileSelection(false);
                return;
            }

            const parts = file.name.split(".");
            const extension = parts.length > 1 ? parts.pop().toLowerCase() : "";

            if (!allowedExtensions.includes(extension)) {
                showError("That format isn't supported. Choose a PDF, DOCX or TXT file.");
                resetFileSelection(true);
                return;
            }

            if (file.size === 0) {
                showError("The selected document looks empty. Choose another file.");
                resetFileSelection(true);
                return;
            }

            if (file.size > maxFileSize) {
                showError("This file is larger than the 9 MB maximum.");
                resetFileSelection(true);
                return;
            }

            // Validate the actual PDF signature before displaying the file preview.
            if (extension === "pdf") {
                isValidatingFile = true;
                updateReadiness();

                try {
                    const headerBuffer = await file.slice(0, 1024).arrayBuffer();
                    const header = new TextDecoder().decode(headerBuffer);

                    // Ignore outdated validation if the user selected another file.
                    if (!documentInput.files || documentInput.files[0] !== file) {
                        return;
                    }

                    if (!header.includes("%PDF-")) {
                        isValidatingFile = false;
                        showError("This file is not a valid PDF. Please choose a genuine PDF document.");
                        resetFileSelection(true);
                        return;
                    }

                    isValidatingFile = false;
                } catch (_error) {
                    // Ignore outdated validation errors if the user selected another file.
                    if (!documentInput.files || documentInput.files[0] !== file) {
                        return;
                    }

                    isValidatingFile = false;
                    showError("Unable to read this file. Please choose another document.");
                    resetFileSelection(true);
                    return;
                }
            }

            const upperExt = extension.toUpperCase();

            if (fileName) {
                fileName.textContent = file.name;
            }
            if (fileSize) {
                fileSize.textContent = upperExt + " \u00B7 " + formatFileSize(file.size);
            }
            if (fileExtension) {
                fileExtension.textContent = upperExt;
            }
            if (docSummaryFile) {
                docSummaryFile.textContent = file.name;
                docSummaryFile.title = file.name;
            }
            if (docSummaryFormat) {
                docSummaryFormat.textContent = upperExt;
            }

            uploadZone.classList.add("dlv-is-hidden");
            filePreview.classList.remove("dlv-is-hidden");
            pulseElement(filePreview.querySelector(".dlv-file-preview"));
            updateReadiness();
        }

        updateDocSummary();
        if (documentInput.files && documentInput.files.length > 0) {
            displaySelectedFile(documentInput.files[0]);
        } else {
            updateReadiness();
        }

        form.addEventListener("change", (event) => {
            if (event.target.name === "question_count") {
                updateDocSummary();
                updateReadiness();
            }
        });

        // Preserves existing preview cleanly if the user opens and cancels the picker.
        documentInput.addEventListener("change", function () {
            if (this.files && this.files.length > 0) {
                displaySelectedFile(this.files[0]);
            }
        });

        if (browseButton) {
            browseButton.addEventListener("click", () => {
                documentInput.click();
            });
        }

        if (changeButton) {
            changeButton.addEventListener("click", () => {
                documentInput.click();
            });
        }

        if (removeButton) {
            removeButton.addEventListener("click", () => {
                resetFileSelection(false);
                if (browseButton) {
                    browseButton.focus();
                }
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

            if (files.length > 1) {
                showError("Please upload one document at a time.");
                resetFileSelection(true);
                return;
            }

            if (typeof DataTransfer === "undefined") {
                showError("Drag-and-drop isn't supported in this browser. Use Browse files to select your document.");
                resetFileSelection(true);
                return;
            }

            let assigned = false;
            try {
                const transfer = new DataTransfer();
                transfer.items.add(files[0]);
                documentInput.files = transfer.files;
                assigned = Boolean(documentInput.files && documentInput.files.length > 0);
            } catch (_err) {
                assigned = false;
            }

            if (!assigned) {
                showError("We couldn't attach that dropped file. Use Browse files to select it.");
                resetFileSelection(true);
                return;
            }

            displaySelectedFile(documentInput.files[0]);
        });

        const uploadModalInstance =
            modalEl && typeof window.bootstrap !== "undefined" && window.bootstrap.Modal
                ? window.bootstrap.Modal.getOrCreateInstance(modalEl)
                : null;

        if (modalEl && uploadModalInstance) {
            bindModalFocusTrap(
                modalEl,
                () => (isSubmitting ? null : generateButton),
                modalCancel,
                () => [
                    document.querySelector(".dlv-skip-link"),
                    document.querySelector(".dlv-header"),
                    form.closest("section") || document.querySelector(".dlv-section"),
                    document.querySelector(".dlv-footer"),
                ]
            );

            modalEl.addEventListener("hide.bs.modal", (event) => {
                if (isSubmitting) {
                    event.preventDefault();
                }
            });

            if (modalConfirm) {
                modalConfirm.addEventListener("click", () => {
                    if (isSubmitting || isValidatingFile || !documentInput.files || !documentInput.files.length) {
                        return;
                    }
                    isSubmitting = true;
                    confirmedBypass = true;
                    const activeFile = documentInput.files[0];

                    if (modalTitle) {
                        modalTitle.textContent = "Preparing your quiz\u2026";
                    }
                    if (confirmView) {
                        confirmView.classList.add("dlv-is-hidden");
                    }
                    if (pendingView) {
                        pendingView.classList.remove("dlv-is-hidden");
                    }
                    if (pendingFile && activeFile) {
                        pendingFile.textContent = "File: " + activeFile.name;
                    }
                    if (modalFooter) {
                        modalFooter.classList.add("dlv-is-hidden");
                    }
                    if (modalClose) {
                        modalClose.classList.add("dlv-is-hidden");
                    }
                    if (modalCancel) {
                        modalCancel.disabled = true;
                    }
                    modalConfirm.disabled = true;

                    if (generateButton) {
                        generateButton.dataset.submitting = "true";
                        generateButton.setAttribute("aria-busy", "true");
                        generateButton.disabled = true;
                    }
                    if (changeButton) {
                        changeButton.disabled = true;
                    }
                    if (removeButton) {
                        removeButton.disabled = true;
                    }
                    if (docHint) {
                        docHint.classList.add("is-ready");
                        docHint.textContent = "Preparing your quiz\u2026";
                    }

                    form.submit();
                });
            }
        }

        form.addEventListener("submit", (event) => {
            if (confirmedBypass) {
                return;
            }
            if (isValidatingFile) {
                event.preventDefault();
                updateReadiness();
                return;
            }
            if (!documentInput.files || !documentInput.files.length || currentErrorMessage) {
                event.preventDefault();
                if (!currentErrorMessage) {
                    showError("Select a PDF, DOCX or TXT document first.");
                }
                if (browseButton && !uploadZone.classList.contains("dlv-is-hidden")) {
                    browseButton.focus();
                }
                updateReadiness();
                return;
            }

            if (uploadModalInstance) {
                event.preventDefault();
                resetLoadingState();
                const file = documentInput.files[0];
                const parts = file.name.split(".");
                const ext = parts.length > 1 ? parts.pop().toUpperCase() : "FILE";
                const selectedCount = form.querySelector('input[name="question_count"]:checked');
                if (modalFile) {
                    modalFile.textContent = file.name;
                    modalFile.title = file.name;
                }
                if (modalFormat) {
                    modalFormat.textContent = ext;
                }
                if (modalCount && selectedCount) {
                    modalCount.textContent = selectedCount.value + " Questions";
                }
                uploadModalInstance.show();
                return;
            }
        });

        window.addEventListener("pageshow", (event) => {
            if (event.persisted) {
                resetLoadingState();
                if (uploadModalInstance) {
                    uploadModalInstance.hide();
                }
            }
        });
    }

    /* ----------------------------------------------------------------------
       Shared Modal Accessibility Helper (focus trap, inert background, restore)
       ---------------------------------------------------------------------- */
    function bindModalFocusTrap(modalEl, getTrigger, initialFocusEl, getInertTargets) {
        const focusableSelector =
            'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
        let inertApplied = [];

        function applyInert() {
            inertApplied = [];
            const targets = typeof getInertTargets === "function" ? getInertTargets() : [];
            targets.forEach((el) => {
                if (el && !el.contains(modalEl) && !el.hasAttribute("inert")) {
                    el.setAttribute("inert", "");
                    inertApplied.push(el);
                }
            });
        }

        function releaseInert() {
            inertApplied.forEach((el) => el.removeAttribute("inert"));
            inertApplied = [];
        }

        function trapTab(event) {
            if (event.key !== "Tab" || !modalEl.classList.contains("show")) {
                return;
            }
            const items = Array.from(modalEl.querySelectorAll(focusableSelector)).filter(
                (el) => el.offsetParent !== null && !el.disabled
            );
            if (!items.length) {
                return;
            }
            const first = items[0];
            const last = items[items.length - 1];
            const active = document.activeElement;
            if (event.shiftKey) {
                if (active === first || !modalEl.contains(active)) {
                    event.preventDefault();
                    last.focus();
                }
            } else if (active === last || !modalEl.contains(active)) {
                event.preventDefault();
                first.focus();
            }
        }

        modalEl.addEventListener("show.bs.modal", () => {
            applyInert();
        });

        modalEl.addEventListener("shown.bs.modal", () => {
            document.addEventListener("keydown", trapTab, true);
            const target = initialFocusEl || modalEl.querySelector(focusableSelector);
            if (target && typeof target.focus === "function") {
                target.focus();
            }
        });

        modalEl.addEventListener("hidden.bs.modal", () => {
            document.removeEventListener("keydown", trapTab, true);
            releaseInert();
            const trigger = typeof getTrigger === "function" ? getTrigger() : null;
            if (trigger && typeof trigger.focus === "function") {
                window.requestAnimationFrame(() => trigger.focus({ preventScroll: true }));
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
        const navButtons = form.querySelectorAll("[data-qnav-index]");
        const cards = form.querySelectorAll("[data-question-card]");

        let bypassModal = false;

        function setCurrentQuestion(index) {
            navButtons.forEach((btn) => {
                btn.classList.toggle("is-current", btn.getAttribute("data-qnav-index") === String(index));
            });
        }

        navButtons.forEach((btn) => {
            btn.addEventListener("click", () => {
                setCurrentQuestion(btn.getAttribute("data-qnav-index"));
            });
        });

        if (cards.length && "IntersectionObserver" in window) {
            const tracker = new IntersectionObserver(
                (entries) => {
                    const visible = entries
                        .filter((e) => e.isIntersecting)
                        .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
                    if (visible) {
                        setCurrentQuestion(visible.target.getAttribute("data-question-card"));
                    }
                },
                { threshold: [0.35, 0.6], rootMargin: "-140px 0px -40% 0px" }
            );
            cards.forEach((card) => tracker.observe(card));
        }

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

                const card = form.querySelector('[data-question-card="' + key + '"]');
                if (card) {
                    card.classList.toggle("is-answered", isDone);
                }

                const navBtn = form.querySelector('[data-qnav-index="' + key + '"]');
                if (navBtn) {
                    navBtn.classList.toggle("is-answered", isDone);
                }

                const badge = form.querySelector('[data-question-status="' + key + '"]');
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
                setCurrentQuestion(event.target.getAttribute("data-question-index"));
            }
        });

        if (modalEl && typeof window.bootstrap !== "undefined" && window.bootstrap.Modal) {
            const modalInstance = window.bootstrap.Modal.getOrCreateInstance(modalEl);
            const keepReviewingBtn = modalEl.querySelector('[data-bs-dismiss="modal"].dlv-btn--secondary') || modalEl.querySelector('[data-bs-dismiss="modal"]');
            let lastSubmitTrigger = null;

            bindModalFocusTrap(
                modalEl,
                () => (bypassModal ? null : lastSubmitTrigger),
                keepReviewingBtn,
                () => [
                    document.querySelector(".dlv-skip-link"),
                    document.querySelector(".dlv-header"),
                    document.querySelector(".dlv-footer"),
                    form.querySelector(".dlv-attempt-bar"),
                    form.querySelector("section"),
                ]
            );

            form.addEventListener("submit", (event) => {
                if (bypassModal) {
                    return;
                }
                event.preventDefault();
                lastSubmitTrigger = event.submitter || document.activeElement;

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
                              " unanswered. That is allowed\u2014submit whenever you are ready to review the explanations."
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

        // Terminate Quiz Confirmation Modal (calls backend terminate endpoint; never submits grading form)
        const exitTrigger = document.getElementById("dlv-exit-trigger");
        const exitModalEl = document.getElementById("dlvExitModal");
        const exitContinue = document.getElementById("dlv-exit-continue");
        const exitConfirm = document.getElementById("dlv-exit-confirm");
        const exitError = document.getElementById("dlv-exit-error");
        const exitErrorText = document.getElementById("dlv-exit-error-text");

        if (exitTrigger && exitModalEl && typeof window.bootstrap !== "undefined" && window.bootstrap.Modal) {
            const exitModalInstance = window.bootstrap.Modal.getOrCreateInstance(exitModalEl);
            let isTerminating = false;

            function setExitError(message) {
                if (!exitError) {
                    return;
                }
                if (exitErrorText) {
                    exitErrorText.textContent = message;
                }
                exitError.classList.toggle("dlv-is-hidden", !message);
            }

            function resetExitControls() {
                isTerminating = false;
                if (exitConfirm) {
                    exitConfirm.disabled = false;
                    exitConfirm.textContent = "Terminate Quiz";
                }
                if (exitContinue) {
                    exitContinue.disabled = false;
                }
            }

            bindModalFocusTrap(
                exitModalEl,
                () => (isTerminating ? null : exitTrigger),
                exitContinue,
                () => [
                    document.querySelector(".dlv-skip-link"),
                    document.querySelector(".dlv-header"),
                    document.querySelector(".dlv-footer"),
                    form.querySelector(".dlv-attempt-bar"),
                    form.querySelector("section"),
                ]
            );

            exitModalEl.addEventListener("hide.bs.modal", (event) => {
                if (isTerminating) {
                    event.preventDefault();
                }
            });

            exitTrigger.addEventListener("click", () => {
                if (isTerminating) {
                    return;
                }
                setExitError("");
                resetExitControls();
                exitModalInstance.show();
            });

            if (exitConfirm) {
                exitConfirm.addEventListener("click", () => {
                    if (isTerminating) {
                        return;
                    }

                    const terminateUrl = exitConfirm.getAttribute("data-terminate-url");
                    const dashboardUrl = exitConfirm.getAttribute("data-dashboard-url") || "/dashboard";
                    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
                    const csrfToken = csrfMeta ? csrfMeta.getAttribute("content") : "";

                    if (!terminateUrl) {
                        setExitError("Termination endpoint is unavailable. Please reload the page and try again.");
                        return;
                    }

                    if (!csrfToken) {
                        setExitError("Security token is missing. Please reload the page and try again.");
                        return;
                    }

                    if (typeof window.fetch !== "function") {
                        setExitError("Your browser does not support asynchronous quiz termination. Please use a modern browser.");
                        return;
                    }

                    isTerminating = true;
                    setExitError("");
                    exitConfirm.disabled = true;
                    exitConfirm.textContent = "Terminating\u2026";
                    if (exitContinue) {
                        exitContinue.disabled = true;
                    }

                    window
                        .fetch(terminateUrl, {
                            method: "POST",
                            headers: {
                                "X-CSRFToken": csrfToken,
                                "Accept": "application/json",
                            },
                            credentials: "same-origin",
                        })
                        .then(async (response) => {
                            const contentType = response.headers.get("content-type") || "";
                            let data = null;
                            if (contentType.includes("application/json")) {
                                try {
                                    data = await response.json();
                                } catch (_) {
                                    data = null;
                                }
                            }

                            if (response.redirected) {
                                throw new Error("Your session may have expired. Please refresh and sign in again.");
                            }

                            if (!response.ok) {
                                const msg =
                                    (data && (data.message || data.error)) ||
                                    (response.status === 400
                                        ? "Security validation failed. Please reload the page and try again."
                                        : response.status === 404
                                        ? "This quiz session was not found or is no longer active."
                                        : "Unable to terminate the quiz (HTTP " + response.status + "). Please try again.");
                                throw new Error(msg);
                            }

                            if (!data || data.success !== true) {
                                const msg = (data && (data.message || data.error)) || "Unable to terminate the quiz right now. Please try again.";
                                throw new Error(msg);
                            }

                            window.location.assign(dashboardUrl);
                        })
                        .catch((err) => {
                            resetExitControls();
                            setExitError(err && err.message ? err.message : "Network error while terminating the quiz. Please try again.");
                        });
                });
            }

            window.addEventListener("pageshow", (event) => {
                if (event.persisted) {
                    setExitError("");
                    resetExitControls();
                    exitModalInstance.hide();
                }
            });
        }
    }

    /* ----------------------------------------------------------------------
       8. Score Ring Subtle Entrance (result.html)
       ---------------------------------------------------------------------- */
    function initScoreRing() {
        const ring = document.querySelector("[data-dlv-ring-offset]");
        if (!ring || prefersReducedMotion()) {
            return;
        }

        const targetOffset = ring.getAttribute("data-dlv-ring-offset");
        ring.style.strokeDashoffset = "427.256";
        window.requestAnimationFrame(() => {
            window.requestAnimationFrame(() => {
                ring.style.strokeDashoffset = targetOffset;
            });
        });
    }

    /* ----------------------------------------------------------------------
       9. Result Review Filters with Feature-Detected View Transitions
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

        function applyFilter(activeBtn) {
            const filter = activeBtn.getAttribute("data-filter") || "all";

            buttons.forEach((b) => {
                const active = b === activeBtn;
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
        }

        buttons.forEach((btn) => {
            btn.addEventListener("click", () => {
                if (typeof document.startViewTransition === "function" && !prefersReducedMotion()) {
                    document.startViewTransition(() => applyFilter(btn));
                } else {
                    applyFilter(btn);
                }
            });
        });
    }

    /* ----------------------------------------------------------------------
       10. Logout Confirmation Modal (base.html)
           Frontend-only POST via fetch(redirect: "manual") so the existing
           Flask logout route clears the session, then the browser lands on
           the public home page (url_for('main.home')).
           Falls back to native POST if JS or fetch is unavailable.
       ---------------------------------------------------------------------- */
    function initLogoutModal() {
        const form = document.getElementById("dlv-logout-form");
        const trigger = document.getElementById("dlv-logout-trigger");
        const modalEl = document.getElementById("dlvLogoutModal");
        const cancelBtn = document.getElementById("dlv-logout-cancel");
        const confirmBtn = document.getElementById("dlv-logout-confirm");
        const errorBox = document.getElementById("dlv-logout-error");
        const errorText = document.getElementById("dlv-logout-error-text");

        if (!form || !modalEl || !confirmBtn) {
            return;
        }

        if (typeof window.bootstrap === "undefined" || !window.bootstrap.Modal) {
            return;
        }

        const modalInstance = window.bootstrap.Modal.getOrCreateInstance(modalEl);
        const redirectTarget = form.getAttribute("data-logout-redirect") || "/";
        let inFlight = false;
        let nativeFallback = false;

        function setLogoutError(message) {
            if (!errorBox) {
                return;
            }
            if (errorText) {
                errorText.textContent = message;
            }
            errorBox.classList.toggle("dlv-is-hidden", !message);
        }

        function resetButtons() {
            inFlight = false;
            confirmBtn.disabled = false;
            confirmBtn.textContent = "Sign out";
            if (cancelBtn) {
                cancelBtn.disabled = false;
            }
        }

        bindModalFocusTrap(
            modalEl,
            () => (inFlight ? null : trigger),
            cancelBtn,
            () => [
                document.querySelector(".dlv-skip-link"),
                document.querySelector(".dlv-header"),
                document.querySelector("#dlv-main"),
                document.querySelector(".dlv-footer"),
            ]
        );

        form.addEventListener("submit", (event) => {
            if (nativeFallback) {
                return;
            }
            event.preventDefault();
            setLogoutError("");
            resetButtons();
            modalInstance.show();
        });

        confirmBtn.addEventListener("click", () => {
            if (inFlight) {
                return;
            }

            if (typeof window.fetch !== "function" || typeof window.FormData !== "function") {
                nativeFallback = true;
                form.submit();
                return;
            }

            inFlight = true;
            setLogoutError("");
            confirmBtn.disabled = true;
            confirmBtn.textContent = "Signing out\u2026";
            if (cancelBtn) {
                cancelBtn.disabled = true;
            }

            window
                .fetch(form.action, {
                    method: "POST",
                    body: new FormData(form),
                    credentials: "same-origin",
                    redirect: "manual"
                })
                .then((response) => {
                    // Opaque redirect = expected 302 from Flask logout route after Set-Cookie.
                    if (response.type === "opaqueredirect" || response.ok) {
                        window.location.assign(redirectTarget);
                        return;
                    }
                    throw new Error("Unexpected response (" + response.status + ")");
                })
                .catch(() => {
                    resetButtons();
                    setLogoutError("Unable to complete sign out right now. Please try again.");
                });
        });
    }

    /* ----------------------------------------------------------------------
       11. Cursor-Reactive Particle Mesh (Hero Canvas 2D)
           Inspired by https://antigravity.google/ & React Bits Antigravity-JS-CSS.
           Pure Canvas 2D, zero dependencies, Graphite/Silver/Warm Yellow palette.
       ---------------------------------------------------------------------- */
    function initInteractiveMesh() {
        const canvas = document.getElementById("dlv-mesh-canvas");
        if (!canvas || !canvas.getContext) {
            return;
        }

        const hero = canvas.closest(".dlv-hero");
        const ctx = canvas.getContext("2d");
        if (!hero || !ctx) {
            return;
        }

        const dprCap = 2;
        let width = 0;
        let height = 0;
        let dpr = 1;
        let cols = 0;
        let rows = 0;
        let spacing = 64;
        let nodes = [];
        let ripples = [];
        let rafId = 0;
        let lastTime = 0;
        let elapsed = 0;
        let isVisible = true;
        let isPageVisible = document.visibilityState !== "hidden";

        const pointer = {
            x: -9999,
            y: -9999,
            targetX: -9999,
            targetY: -9999,
            active: false,
            strength: 0
        };

        const reduced = prefersReducedMotion();
        const fine = hasFinePointer();

        function buildGrid() {
            const rect = hero.getBoundingClientRect();
            width = Math.max(1, Math.round(rect.width));
            height = Math.max(1, Math.round(rect.height));
            dpr = Math.min(window.devicePixelRatio || 1, dprCap);

            canvas.width = Math.round(width * dpr);
            canvas.height = Math.round(height * dpr);
            canvas.style.width = width + "px";
            canvas.style.height = height + "px";
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

            // Adaptive density: lighter on narrow/touch devices for crisp 60 FPS
            if (width < 576) {
                spacing = 74;
            } else if (width < 992) {
                spacing = 68;
            } else if (width > 1600) {
                spacing = 68;
            } else {
                spacing = 62;
            }

            cols = Math.ceil(width / spacing) + 2;
            rows = Math.ceil(height / spacing) + 2;

            const offsetX = (width - (cols - 1) * spacing) * 0.5;
            const offsetY = (height - (rows - 1) * spacing) * 0.5;

            nodes = new Array(cols * rows);
            for (let r = 0; r < rows; r++) {
                for (let c = 0; c < cols; c++) {
                    const idx = r * cols + c;
                    // Subtle organic stagger so mesh reads like scientific fabric, not a spreadsheet
                    const jitterSeed = Math.sin(c * 12.9898 + r * 78.233) * 43758.5453;
                    const j1 = (jitterSeed - Math.floor(jitterSeed) - 0.5) * spacing * 0.18;
                    const jitterSeed2 = Math.sin(c * 39.3468 + r * 11.135) * 24634.6345;
                    const j2 = (jitterSeed2 - Math.floor(jitterSeed2) - 0.5) * spacing * 0.18;

                    const hx = offsetX + c * spacing + j1;
                    const hy = offsetY + r * spacing + j2;
                    const phaseSeed = Math.sin(idx * 19.19) * 14375.54;
                    const phase = (phaseSeed - Math.floor(phaseSeed)) * Math.PI * 2;
                    const highlightSeed = Math.abs(Math.sin(idx * 47.37));

                    nodes[idx] = {
                        homeX: hx,
                        homeY: hy,
                        x: hx,
                        y: hy,
                        vx: 0,
                        vy: 0,
                        phase: phase,
                        glow: 0,
                        isAccentNode: highlightSeed > 0.935,
                        radius: 1.15 + (phaseSeed - Math.floor(phaseSeed)) * 0.85
                    };
                }
            }
        }

        function drawFrame(dt) {
            ctx.clearRect(0, 0, width, height);

            // Smooth pointer interpolation
            const lerp = Math.min(1, dt * 10);
            if (pointer.active) {
                pointer.x += (pointer.targetX - pointer.x) * lerp;
                pointer.y += (pointer.targetY - pointer.y) * lerp;
                pointer.strength += (1 - pointer.strength) * Math.min(1, dt * 8);
            } else {
                pointer.strength += (0 - pointer.strength) * Math.min(1, dt * 4);
            }

            const influenceRadius = Math.max(150, Math.min(240, width * 0.19));
            const influenceSq = influenceRadius * influenceRadius;
            const spring = 0.085;
            const damping = 0.82;
            const t = elapsed;

            // Advance click ripples
            for (let i = ripples.length - 1; i >= 0; i--) {
                const rp = ripples[i];
                rp.radius += dt * 360;
                rp.alpha -= dt * 1.15;
                if (rp.alpha <= 0) {
                    ripples.splice(i, 1);
                }
            }

            // Update node positions with wave drift + cursor deformation + click ripple
            for (let i = 0; i < nodes.length; i++) {
                const n = nodes[i];
                let targetX = n.homeX;
                let targetY = n.homeY;
                let glowTarget = 0;

                if (!reduced) {
                    // Calm ambient wave field (inspired by Antigravity shader drift)
                    const waveX = Math.sin(n.homeY * 0.0085 + t * 0.55 + n.phase * 0.25) * 4.5;
                    const waveY = Math.cos(n.homeX * 0.0075 - t * 0.48 + n.phase * 0.2) * 4.5;
                    targetX += waveX;
                    targetY += waveY;

                    // Cursor displacement field
                    if (pointer.strength > 0.01) {
                        const dx = n.homeX - pointer.x;
                        const dy = n.homeY - pointer.y;
                        const distSq = dx * dx + dy * dy;
                        if (distSq < influenceSq && distSq > 0.0001) {
                            const dist = Math.sqrt(distSq);
                            const norm = 1 - dist / influenceRadius;
                            // Smooth cubic falloff so neighbouring nodes flex together organically
                            const ease = norm * norm * (3 - 2 * norm);
                            const force = ease * pointer.strength * 28;
                            targetX += (dx / dist) * force;
                            targetY += (dy / dist) * force;
                            glowTarget = Math.max(glowTarget, ease * pointer.strength);
                        }
                    }

                    // Expanding click ripples
                    for (let r = 0; r < ripples.length; r++) {
                        const rp = ripples[r];
                        const rdx = n.homeX - rp.x;
                        const rdy = n.homeY - rp.y;
                        const rdist = Math.sqrt(rdx * rdx + rdy * rdy);
                        const band = Math.abs(rdist - rp.radius);
                        if (band < 48 && rdist > 0.001) {
                            const wave = (1 - band / 48) * rp.alpha;
                            targetX += (rdx / rdist) * wave * 18;
                            targetY += (rdy / rdist) * wave * 18;
                            glowTarget = Math.max(glowTarget, wave * 0.9);
                        }
                    }

                    n.vx = (n.vx + (targetX - n.x) * spring) * damping;
                    n.vy = (n.vy + (targetY - n.y) * spring) * damping;
                    n.x += n.vx;
                    n.y += n.vy;
                } else {
                    n.x = n.homeX;
                    n.y = n.homeY;
                }

                n.glow += (glowTarget - n.glow) * Math.min(1, dt * 10);
            }

            // Draw cohesive neighbour connections (silver base, warm-yellow accent near cursor)
            ctx.lineWidth = 1;
            const centerX = width * 0.5;
            const centerY = height * 0.46;
            const maxCenterDist = Math.hypot(width * 0.55, height * 0.58);

            function drawEdge(a, b) {
                const midX = (a.x + b.x) * 0.5;
                const midY = (a.y + b.y) * 0.5;
                const edgeGlow = Math.max(a.glow, b.glow);
                // Gently dim behind hero wordmark so typography always stays effortless to read
                const cDist = Math.hypot(midX - centerX, midY - centerY);
                const centerFade = Math.min(1, 0.34 + (cDist / maxCenterDist) * 0.72);

                if (edgeGlow > 0.08) {
                    const yAlpha = Math.min(0.46, 0.09 + edgeGlow * 0.36) * centerFade;
                    ctx.strokeStyle = `rgba(255, 201, 60, ${yAlpha.toFixed(3)})`;
                } else {
                    const sAlpha = 0.075 * centerFade;
                    ctx.strokeStyle = `rgba(217, 218, 220, ${sAlpha.toFixed(3)})`;
                }

                ctx.beginPath();
                ctx.moveTo(a.x, a.y);
                ctx.lineTo(b.x, b.y);
                ctx.stroke();
            }

            for (let r = 0; r < rows; r++) {
                for (let c = 0; c < cols; c++) {
                    const idx = r * cols + c;
                    const a = nodes[idx];
                    if (c + 1 < cols) {
                        drawEdge(a, nodes[idx + 1]);
                    }
                    if (r + 1 < rows) {
                        drawEdge(a, nodes[idx + cols]);
                    }
                    // Subtle diagonal fabric weave every alternate cell
                    if ((r + c) % 2 === 0 && c + 1 < cols && r + 1 < rows) {
                        drawEdge(a, nodes[idx + cols + 1]);
                    }
                }
            }

            // Draw nodes
            for (let i = 0; i < nodes.length; i++) {
                const n = nodes[i];
                const cDist = Math.hypot(n.x - centerX, n.y - centerY);
                const centerFade = Math.min(1, 0.32 + (cDist / maxCenterDist) * 0.75);

                if (n.glow > 0.05) {
                    const alpha = Math.min(0.95, 0.25 + n.glow * 0.7) * centerFade;
                    ctx.fillStyle = `rgba(255, 201, 60, ${alpha.toFixed(3)})`;
                    ctx.beginPath();
                    ctx.arc(n.x, n.y, n.radius + n.glow * 1.45, 0, Math.PI * 2);
                    ctx.fill();
                } else if (n.isAccentNode) {
                    const alpha = 0.38 * centerFade;
                    ctx.fillStyle = `rgba(255, 201, 60, ${alpha.toFixed(3)})`;
                    ctx.beginPath();
                    ctx.arc(n.x, n.y, n.radius + 0.35, 0, Math.PI * 2);
                    ctx.fill();
                } else {
                    const alpha = 0.24 * centerFade;
                    ctx.fillStyle = `rgba(217, 218, 220, ${alpha.toFixed(3)})`;
                    ctx.beginPath();
                    ctx.arc(n.x, n.y, n.radius, 0, Math.PI * 2);
                    ctx.fill();
                }
            }
        }

        function tick(now) {
            if (!isVisible || !isPageVisible) {
                rafId = 0;
                return;
            }
            const dt = lastTime ? Math.min(0.05, (now - lastTime) / 1000) : 0.016;
            lastTime = now;
            elapsed += dt;
            drawFrame(dt);
            rafId = window.requestAnimationFrame(tick);
        }

        function start() {
            if (reduced) {
                drawFrame(0.016);
                return;
            }
            if (!rafId && isVisible && isPageVisible) {
                lastTime = 0;
                rafId = window.requestAnimationFrame(tick);
            }
        }

        function stop() {
            if (rafId) {
                window.cancelAnimationFrame(rafId);
                rafId = 0;
            }
        }

        function updatePointer(event) {
            const rect = hero.getBoundingClientRect();
            const inside =
                event.clientX >= rect.left &&
                event.clientX <= rect.right &&
                event.clientY >= rect.top &&
                event.clientY <= rect.bottom;

            if (inside) {
                const lx = event.clientX - rect.left;
                const ly = event.clientY - rect.top;
                if (!pointer.active) {
                    pointer.x = lx;
                    pointer.y = ly;
                }
                pointer.targetX = lx;
                pointer.targetY = ly;
                pointer.active = true;
            } else {
                pointer.active = false;
            }
        }

        buildGrid();
        start();

        if (!reduced) {
            window.addEventListener("pointermove", updatePointer, { passive: true });
            document.documentElement.addEventListener("pointerleave", () => {
                pointer.active = false;
            });

            window.addEventListener(
                "pointerdown",
                (event) => {
                    const rect = hero.getBoundingClientRect();
                    if (
                        event.clientY >= rect.top &&
                        event.clientY <= rect.bottom &&
                        event.clientX >= rect.left &&
                        event.clientX <= rect.right
                    ) {
                        const lx = event.clientX - rect.left;
                        const ly = event.clientY - rect.top;
                        ripples.push({ x: lx, y: ly, radius: 8, alpha: 0.9 });
                        if (ripples.length > 3) {
                            ripples.shift();
                        }
                        if (!fine) {
                            pointer.targetX = lx;
                            pointer.targetY = ly;
                            pointer.x = lx;
                            pointer.y = ly;
                            pointer.active = true;
                            window.setTimeout(() => {
                                pointer.active = false;
                            }, 550);
                        }
                    }
                },
                { passive: true }
            );
        }

        if ("ResizeObserver" in window) {
            const ro = new ResizeObserver(() => {
                buildGrid();
                if (reduced) {
                    drawFrame(0.016);
                }
            });
            ro.observe(hero);
        } else {
            window.addEventListener("resize", () => {
                buildGrid();
                if (reduced) {
                    drawFrame(0.016);
                }
            });
        }

        if ("IntersectionObserver" in window) {
            const io = new IntersectionObserver((entries) => {
                isVisible = entries.some((entry) => entry.isIntersecting);
                if (isVisible) {
                    start();
                } else {
                    stop();
                }
            });
            io.observe(hero);
        }

        document.addEventListener("visibilitychange", () => {
            isPageVisible = document.visibilityState !== "hidden";
            if (isPageVisible) {
                start();
            } else {
                stop();
            }
        });
    }

    document.addEventListener("DOMContentLoaded", () => {
        document.documentElement.classList.add("dlv-js");
        initScrollReveals();
        initInteractiveCards();
        initMagneticElements();
        initPasswordToggles();
        initCreateQuizSummary();
        initDocumentUpload();
        initQuizAttempt();
        initScoreRing();
        initResultFilters();
        initLogoutModal();
        initInteractiveMesh();
    });
})();
