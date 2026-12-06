// Each .js-role-switch button names the card to show in data-target;
// every other signup card gets hidden.
document.querySelectorAll(".js-role-switch").forEach(button => {
    button.onclick = () => {
        const target = document.querySelector(`#${button.dataset.target}`);
        document.querySelectorAll(".auth__card").forEach(card => card.hidden = card !== target);
    };
});
