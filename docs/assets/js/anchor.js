/* The anchor clearance has to clear the sticky header, and the header is not the
   same height at every width: one row on a desktop, two once the navigation
   wraps, three on a phone. Guessing from a breakpoint puts a heading behind the
   header in the bands where it has just wrapped, so measure the header instead
   and keep the number current.

   Nothing here changes the layout: scroll-margin-top only decides where a jump
   to a fragment lands, so setting it late cannot move anything on the page. If
   this file never runs - blocked, no JavaScript, an error - the stylesheet's
   fallback of 88px applies and the page behaves exactly as it did before. */
(function () {
  var root = document.documentElement;
  var jumped = false;

  function set() {
    try {
      var head = document.querySelector('.site-head');
      if (!head) return;
      var h = Math.round(head.getBoundingClientRect().height);
      root.style.setProperty('--anchor-clear', (h + 18) + 'px');
      // The browser has already jumped to the fragment by the time this runs,
      // and it used the fallback. Re-run that jump once, now that the real
      // clearance is known, so a link that arrives with a fragment lands where
      // it should. Only on a fragment load: an ordinary page load never moves.
      if (!jumped && location.hash.length > 1) {
        var el = document.getElementById(location.hash.slice(1));
        if (el) { jumped = true; el.scrollIntoView(); }
      }
    } catch (e) { /* the fallback in the stylesheet stands */ }
  }

  set();
  try {
    window.addEventListener('resize', set, { passive: true });
    window.addEventListener('orientationchange', set);
    window.addEventListener('load', set);
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(set); }
  } catch (e) { /* nothing else to do */ }
}());
