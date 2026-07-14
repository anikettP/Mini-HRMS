/* Core HRMS UI Interaction Engine */
window.addEventListener('DOMContentLoaded', event => {
    const wrapper = document.getElementById("wrapper");
    const toggleButton = document.getElementById("menu-toggle");

    if (toggleButton && wrapper) {
        toggleButton.addEventListener("click", e => {
            e.preventDefault();
            wrapper.classList.toggle("toggled");
        });
    }
});
