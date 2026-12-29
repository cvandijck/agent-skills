// Keep the theme that each browser chose in its localStorage, so a reload brings it back.
// Storage can be disabled or full: the choice then lasts for this page only.
function setupThemeStorage(storageKey) {
    window.trame.utils.themeStorage = {
        read(fallback) {
            try {
                const name = window.localStorage.getItem(storageKey);
                return ['dark', 'light'].includes(name) ? name : fallback;
            } catch {
                return fallback;
            }
        },
        write(name) {
            try {
                window.localStorage.setItem(storageKey, name);
            } catch {}
        },
    };
}
