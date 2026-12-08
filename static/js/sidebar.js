document.addEventListener("DOMContentLoaded", function () {
    const layout = document.querySelector(".app-layout");
    const toggle = document.getElementById("sidebar-toggle");

    if (!layout || !toggle) {
        return;
    }

    const storageKey = "veysa-sidebar-collapsed";

    // Restore the previously saved sidebar state.
    let isCollapsed;

    try {
        const savedState = localStorage.getItem(storageKey);

        isCollapsed = savedState === null
            ? window.matchMedia("(max-width: 700px)").matches
            : savedState === "true";

    } catch {
        isCollapsed = window.matchMedia("(max-width: 700px)").matches;
    }

    // Apply the sidebar state.
    function updateSidebar(collapsed) {
        layout.classList.toggle("sidebar-collapsed", collapsed);

        toggle.setAttribute("aria-expanded", String(!collapsed));

        toggle.setAttribute(
            "aria-label",
            collapsed ? "Expand sidebar" : "Collapse sidebar"
        );
    }

    updateSidebar(isCollapsed);

    // Toggle the sidebar when clicked.
    toggle.addEventListener("click", function () {
        isCollapsed = !layout.classList.contains("sidebar-collapsed");

        updateSidebar(isCollapsed);

        // Remember the user's preference.
        try {
            localStorage.setItem(storageKey, String(isCollapsed));
        } catch {
            // The sidebar still works if browser storage is unavailable.
        }
    });
});