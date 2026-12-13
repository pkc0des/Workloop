// Element Selectors
const sendMessageForm = document.querySelector("#send-message-form");
const messageContent = document.querySelector("#message-content");
const sendMessageButton = document.querySelector("#send-message-btn");
const sendMessageStatus = document.querySelector("#send-message-status");
const messageList = document.querySelector("#message-list");
const messagesEmpty = document.querySelector("#messages-empty");

const connectClientForm = document.querySelector("#connect-client-form");
const connectClientEmail = document.querySelector("#client-email");
const connectClientButton = document.querySelector("#connect-client-btn");
const connectClientStatus = document.querySelector("#connect-client-status");

const approveVersionForm = document.querySelector("#approve-version-form");
const approveVersionMessage = document.querySelector("#approve-version-feedback");
const approveVersionButton = document.querySelector("#approve-version-btn");
const approveVersionStatus = document.querySelector("#approve-version-status");
const approveVersionCompleted = document.querySelector("#approve-version-completed");

const submitReviewForm = document.querySelector("#submit-review-form");
const submitReviewNote = document.querySelector("#submit-review-note");
const submitReviewButton = document.querySelector("#submit-review-btn");
const submitReviewStatus = document.querySelector("#submit-review-status");

const imageInput = document.querySelector("#message-image-input");
const attachFilename = document.querySelector("#attach-filename");

// IDs & Tokens & Misc
const projectId = sendMessageForm.dataset.projectId;
const csrfToken = sendMessageForm.querySelector("[name=csrfmiddlewaretoken]").value;
const sendUrl = sendMessageForm.dataset.sendUrl;

// Event Handlers
if (approveVersionForm) {
    const approveUrl = approveVersionForm.dataset.approveUrl;
    const reviewButtons = approveVersionForm.querySelectorAll("button[type=submit]");

    approveVersionForm.onsubmit = async (event) => {
        event.preventDefault();

        // Which button was clicked: "approve" or "changes"
        const decision = event.submitter?.value || "approve";
        const message = approveVersionMessage.value.trim();

        if (decision === "changes" && !message) {
            setStatus(approveVersionStatus, "Tell your freelancer what to change first.", "error");
            approveVersionMessage.focus();
            return;
        }

        reviewButtons.forEach((button) => button.disabled = true);
        setStatus(approveVersionStatus, decision === "changes" ? "Sending your changes..." : "Approving...");

        try {
            // The server posts the note to the thread itself, so status and message can't get out of sync
            const payload = {
                "project_id": Number(projectId),
                "decision": decision,
                "message": message,
                "completed": Boolean(approveVersionCompleted?.checked)
            }

            const response = await fetch(approveUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                setStatus(approveVersionStatus, data.error || "Could not save your review.", "error");
                return;
            }

            location.reload();
        } catch {
            setStatus(approveVersionStatus, "Could not save your review. Please check your connection and try again.", "error");
        } finally {
            reviewButtons.forEach((button) => button.disabled = false);
        }
    }
}

if (submitReviewForm) {
    const submitReviewUrl = submitReviewForm.dataset.submitUrl;

    submitReviewForm.onsubmit = async (event) => {
        event.preventDefault();

        submitReviewButton.disabled = true;
        setStatus(submitReviewStatus, "Submitting...");

        try {
            const payload = {
                "project_id": Number(projectId),
                "message": submitReviewNote.value.trim()
            }

            const response = await fetch(submitReviewUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                setStatus(submitReviewStatus, data.error || "Could not submit for review.", "error");
                return;
            }

            location.reload();
        } catch {
            setStatus(submitReviewStatus, "Could not submit for review. Please check your connection and try again.", "error");
        } finally {
            submitReviewButton.disabled = false;
        }
    }
}

// Show the picked image's filename next to the paperclip
if (imageInput && attachFilename) {
    imageInput.onchange = () => {
        attachFilename.textContent = imageInput.files[0]?.name || "";
    }
}

if (connectClientForm) {
    const connectUrl = connectClientForm.dataset.connectUrl;

    connectClientForm.onsubmit = async (event) => {
        event.preventDefault();

        const clientEmail = connectClientEmail.value.trim();
        // Check that the user actually entered a client email
        if (!clientEmail) {
            connectClientStatus.textContent = "Enter an email first.";
            return;
        }

        // Disable connection form while the request is happening
        connectClientButton.disabled = true;
        connectClientStatus.textContent = "Connecting...";

        // Create the payload to the server
        const payload = {
            "client_email": clientEmail,
            "project_id": Number(projectId)
        }

        try {
            const response = await fetch(connectUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },
                body: JSON.stringify(payload)
            });

            const data = await response.json();

            if (!response.ok) {
                connectClientStatus.textContent = data.error || "Could not connect client.";
                return;
            }

            location.reload();
        } catch (error) {
            connectClientStatus.textContent = "Could not connect client. Please check your connection and try again.";
        } finally {
            connectClientButton.disabled = false;
        }
    }
}


sendMessageForm.onsubmit = async (event) => {
    event.preventDefault();
    await sendMessage();

}

// Utility Functions
async function sendMessage() {
    const content = messageContent.value.trim();

    if (!content) {
        sendMessageStatus.textContent = "Write a message first.";
        return false;
    }

    // Lock the form while the request is happening
    sendMessageButton.disabled = true;
    sendMessageStatus.textContent = "Sending...";

    // Send POST request
    try {
        const formData = new FormData();
        formData.append('project_id', projectId);
        formData.append('content', content);
        const imageFile = document.querySelector("#message-image-input")?.files[0]

        if (imageFile) {
            formData.append('image', imageFile)
        }
        const response = await fetch(sendUrl, {
            method: "POST",
            headers: { "X-CSRFToken": csrfToken },
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            sendMessageStatus.textContent = data.error || "Could not send message.";
            return false;
        }

        createMessageDiv(data.sender, content, data.image_url)
        resetMessage();
        sendMessageStatus.textContent = ""
        return true;
    } catch (error) {
        sendMessageStatus.textContent = "Could not send message. Check your connection and try again."
        return false;
    } finally {
        sendMessageButton.disabled = false
    }

}
function resetMessage() {
    messageContent.value = '';
    if (imageInput) imageInput.value = "";
    if (attachFilename) attachFilename.textContent = "";
}

// Write a status line and colour it (.is-error / .is-success come from the CSS)
function setStatus(element, text, kind = "") {
    element.textContent = text;
    element.classList.toggle("is-error", kind === "error");
    element.classList.toggle("is-success", kind === "success");
}

// Builds the same markup as the {% for message in project_messages %} loop in
// view_project.html, so the existing .msg-row styles apply automatically.
function createMessageDiv(sender, content, image = null) {
    // <article class="msg-row is-new">
    const messageContainer = document.createElement('article');
    messageContainer.className = 'msg-row is-new';

    // <span class="msg-row__dot">: the unread dot (stays empty for your own messages)
    const dot = document.createElement('span');
    dot.className = 'msg-row__dot';
    dot.setAttribute('aria-hidden', 'true');

    // <div class="row__main">: sender name + message text
    const main = document.createElement('div');
    main.className = 'row__main';

    const senderEl = document.createElement('div');
    senderEl.className = 'row__title';
    senderEl.textContent = sender || 'You';

    const contentEl = document.createElement('p');
    contentEl.className = 'msg-row__text';
    contentEl.textContent = content;   // textContent, not innerHTML, so user text can't inject HTML

    main.append(senderEl, contentEl);

    // <span class="row__date">: same "M j" format as the template (e.g. "Dec 3")
    const dateEl = document.createElement('span');
    dateEl.className = 'row__date';
    dateEl.textContent = new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' });

    if (image) {
        const imgEl = document.createElement('img');
        imgEl.className = 'msg-row__image';
        imgEl.src = image;
        imgEl.alt = 'Attached image';
        main.append(imgEl);
    }

    messageContainer.append(dot, main, dateEl);

    // First message: remove the "No messages yet" placeholder
    if (messagesEmpty) {
        messagesEmpty.remove();
    }

    // Messages are ordered newest first (Meta.ordering = ["-created_at"]), so add to the top
    messageList.prepend(messageContainer);
}

