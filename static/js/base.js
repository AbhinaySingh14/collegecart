// Global site behaviour — loaded on every page after the Bootstrap bundle.

// Force reload when navigating back (prevents stale bfcache pages)
window.addEventListener('pageshow', function (e) {
    if (e.persisted) window.location.reload();
});

// Lazy-load + async-decode all content images (skips CLS via CSS aspect-ratio)
document.querySelectorAll('img:not([loading])').forEach(function (img) {
    img.loading = 'lazy';
    img.decoding = 'async';
});

// Image skeleton → fade-in: mark each image wrapper .is-loaded once its img
// resolves, which hides the shimmer overlay and fades the image in.
(function () {
    var wrapSel = '.card-img-wrap, .product-detail-gallery, ' +
                  '.listing-manage-card .manage-img-wrap, .listing-row .listing-thumb';
    document.querySelectorAll(wrapSel).forEach(function (wrap) {
        var img = wrap.querySelector('img');
        // No <img> (placeholder) → nothing to load, reveal immediately.
        if (!img) { wrap.classList.add('is-loaded'); return; }
        var reveal = function () { wrap.classList.add('is-loaded'); };
        if (img.complete && img.naturalWidth > 0) {
            reveal();
        } else {
            img.addEventListener('load', reveal, { once: true });
            img.addEventListener('error', reveal, { once: true }); // don't shimmer forever
        }
    });
})();

// Top navigation progress bar — a thin gradient bar that animates while the
// browser fetches the next page, then completes on load.
(function () {
    var track = document.createElement('div');
    track.className = 'nav-progress';
    var bar = document.createElement('div');
    bar.className = 'nav-progress__bar';
    track.appendChild(bar);
    document.body.appendChild(track);

    var timer = null;
    var progress = 0;

    function start() {
        if (track.classList.contains('is-active')) return;
        track.classList.add('is-active');
        progress = 8;
        bar.style.width = progress + '%';
        timer = setInterval(function () {
            // Ease toward 90% and stall there until the page actually swaps.
            progress += (90 - progress) * 0.12;
            bar.style.width = progress + '%';
        }, 200);
    }
    function done() {
        if (timer) { clearInterval(timer); timer = null; }
        bar.style.width = '100%';
        track.classList.remove('is-active');
        setTimeout(function () { bar.style.width = '0'; }, 250);
    }

    // Trigger on same-tab internal navigations.
    document.addEventListener('click', function (e) {
        var a = e.target.closest('a');
        if (!a) return;
        var href = a.getAttribute('href');
        if (!href || href.charAt(0) === '#') return;
        if (a.target === '_blank' || a.hasAttribute('download')) return;
        if (a.origin && a.origin !== window.location.origin) return;
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
        start();
    });
    // Trigger on full-page form submits (AJAX forms call preventDefault first).
    document.addEventListener('submit', function (e) {
        if (!e.defaultPrevented) start();
    });
    // Finish whenever we arrive/return (also fires on bfcache restore).
    window.addEventListener('pageshow', done);
    window.addEventListener('pagehide', done);
})();

// Auto button-loading — on a real (non-AJAX) form submit, put the triggering
// submit button into its spinner state so double-clicks are visibly blocked.
document.addEventListener('submit', function (e) {
    if (e.defaultPrevented) return; // AJAX/validation-cancelled forms opt out
    var btn = e.target.querySelector('button[type="submit"], button:not([type]), input[type="submit"]');
    if (btn && !btn.classList.contains('btn--loading')) {
        // Only decorate real .btn buttons; leave bespoke buttons untouched.
        if (btn.classList.contains('btn')) btn.classList.add('btn--loading');
    }
});

// Scroll-aware navbar shadow
(function () {
    var navbar = document.getElementById('mainNavbar');
    if (!navbar) return;
    var onScroll = function () {
        if (window.scrollY > 8) {
            navbar.classList.add('is-scrolled');
        } else {
            navbar.classList.remove('is-scrolled');
        }
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
})();

// Mobile backdrop — show/hide with nav collapse
(function () {
    var toggle = document.querySelector('#mainNavbar .navbar-toggler');
    var collapse = document.getElementById('mainNav');
    var backdrop = document.getElementById('navBackdrop');
    if (!toggle || !collapse || !backdrop) return;
    collapse.addEventListener('show.bs.collapse', function () {
        backdrop.classList.add('show');
    });
    collapse.addEventListener('hide.bs.collapse', function () {
        backdrop.classList.remove('show');
    });
    // Tap backdrop to close
    backdrop.addEventListener('click', function () {
        var bsCollapse = bootstrap.Collapse.getInstance(collapse);
        if (bsCollapse) bsCollapse.hide();
    });
})();

// Auto-dismiss flash messages after 5 seconds
document.querySelectorAll('.toast-custom').forEach(function (toast) {
    setTimeout(function () {
        toast.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(40px)';
        setTimeout(function () { toast.remove(); }, 300);
    }, 5000);
});
