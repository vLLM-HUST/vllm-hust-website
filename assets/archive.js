(() => {
    // Older bookmarks may point to a story or a review rendered after the initial page load.
    function reveal() {
        const id = location.hash.slice(1).replace(/^issue-(\d+)$/, 'issues-$1');
        if (!id) return;
        const section = /^(news|conferences|issues)-/.exec(id)?.[1];
        const target = document.getElementById(id) || (section && document.getElementById(section));
        if (!target) return;
        const details = target.closest('details');
        if (details) details.open = true;
        target.scrollIntoView({ block: 'start' });
    }
    const observer = new MutationObserver(reveal);
    for (const node of document.querySelectorAll('[data-news-list], #issues-content, #issue-list, #issue-archive-list')) {
        observer.observe(node, { childList: true, attributes: true, attributeFilter: ['style'] });
    }
    function stopFollowing() { observer.disconnect(); }
    window.addEventListener('wheel', stopFollowing, { once: true });
    window.addEventListener('touchstart', stopFollowing, { once: true });
    window.addEventListener('keydown', stopFollowing, { once: true });
    window.addEventListener('hashchange', reveal);
    window.addEventListener('load', reveal);
})();
