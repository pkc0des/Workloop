// Element Selectors
const sendMessageForm = document.querySelector("#send-message-form");
const messageContent = document.querySelector("#message-content");
const sendMessageButton = document.querySelector("#send-message-btn");
const sendMessageStatus = document.querySelector("#send-message-status");
const messageList = document.querySelector("#message-list");
const messagesEmpty = document.querySelector("#messages-empty");

// IDs & Tokens
const projectId = sendMessageForm.dataset.projectId;
const csrfToken = sendMessageForm.querySelector("[name=csrfmiddlewaretoken").value;

sendMessageForm.onsubmit = async (event) => {
    event.preventDefault();
}

sendMessageButton.onclick = async () => {
    // Retrieve message content & project_id
    const content = messageContent.value;

    const payload = {
        "project_id": Number(projectId),
        "content": content
    }

    // Send POST request

    const response = await fetch('/projects/send_message', {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken
        }
        body: JSON.stringify(payload)
    })

    if (!response.ok) {
        throw new Error("Could not send message.")
    }

    const data = await response.json()
    console.log(data)

    // Reset Message Form
    resetMessage();
}

function resetMessage() {
    messageContent.value = '';
}
