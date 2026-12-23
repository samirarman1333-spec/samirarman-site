/* The video facade. Nothing is requested from YouTube until the visitor
   presses play: no script, no cookie, no iframe. On click the poster is
   replaced by the player, with autoplay, so it is one tap. */
(function () {
  var facades = document.querySelectorAll('.video-facade');
  Array.prototype.forEach.call(facades, function (facade) {
    facade.addEventListener('click', function () {
      var id = facade.dataset.video;
      if (!id) return;
      var frame = document.createElement('iframe');
      frame.className = 'video-frame';
      frame.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&modestbranding=1';
      frame.title = facade.getAttribute('aria-label') || 'Video';
      frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      frame.allowFullscreen = true;
      frame.setAttribute('loading', 'eager');
      facade.parentNode.replaceChild(frame, facade);
    });
  });
})();
