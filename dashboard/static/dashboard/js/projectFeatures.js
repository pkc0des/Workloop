// Element Selectors
const sendMessageForm = document.querySelector("#send-message-form");
const messageContent = document.querySelector("#message-content");
const sendMessageButton = document.querySelector("#send-message-btn");
const sendMessageStatus = document.querySelector("#send-message-status");
const messageList = document.querySelector("#message-list");
const messagesEmpty = document.querySelector("#messages-empty");

// IDs & Tokens & Misc
const projectId = sendMessageForm.dataset.projectId;
const csrfToken = sendMessageForm.querySelector("[name=csrfmiddlewaretoken]").value;
const sendUrl = sendMessageForm.dataset.sendUrl;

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

    // Retrieve message content & project_id
    const payload = {
        "project_id": Number(projectId),
        "content": content
    }

    // Send POST request

    try {
        const response = await fetch(sendUrl, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            sendMessageStatus.textContent = data.error || "Could not send message.";
            return;
        }

        createMessageDiv(data.sender, content)
        resetMessage();
        sendMessageStatus.textContent = ""
    } catch (error) {
        sendMessageStatus.textContent = "Could not send message. Check your connection and try again."
    } finally {
        sendMessageButton.disabled = false
    }
    
}

function resetMessage() {
    messageContent.value = '';
}

// Builds the same markup as the {% for message in project_messages %} loop in
// view_project.html, so the existing .msg-row styles apply automatically.
function createMessageDiv(sender, content) {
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

    messageContainer.append(dot, main, dateEl);

    // First message: remove the "No messages yet" placeholder
    if (messagesEmpty) {
        messagesEmpty.remove();
    }

    // Messages are ordered newest first (Meta.ordering = ["-created_at"]), so add to the top
    messageList.prepend(messageContainer);
}

