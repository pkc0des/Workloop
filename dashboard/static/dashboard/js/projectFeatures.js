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

// IDs & Tokens & Misc
const projectId = sendMessageForm.dataset.projectId;
const csrfToken = sendMessageForm.querySelector("[name=csrfmiddlewaretoken]").value;
const sendUrl = sendMessageForm.dataset.sendUrl;


// Event Handlers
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

    const content = messageContent.value.trim();

    if (!content) {
        sendMessageStatus.textContent = "Write a message first.";
        return;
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
            headers: {"X-CSRFToken": csrfToken},
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            sendMessageStatus.textContent = data.error || "Could not send message.";
            return;
        }

        createMessageDiv(data.sender, content, data.image_url)
        resetMessage();
        sendMessageStatus.textContent = ""
    } catch (error) {
        sendMessageStatus.textContent = "Could not send message. Check your connection and try again."
    } finally {
        sendMessageButton.disabled = false
    }
}

// Utility Functions
function resetMessage() {
    messageContent.value = '';
    document.querySelector("#message-image-input").value = "";
}

// Builds the same markup as the {% for message in project_messages %} loop in
// view_project.html, so the existing .msg-row styles apply automatically.
function createMessageDiv(sender, content, image=null) {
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

