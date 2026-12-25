/* Analytics consent — Basic consent mode.

   The Google tag is not on the page and is not requested until the visitor
   presses Allow. No request, no cookie and no ping leaves the browser before
   that, and pressing No thanks loads nothing at all.

   The choice is remembered, the bar comes back if it is withdrawn, and the
   tag is switched off and its cookies removed when that happens.

   To turn analytics on, replace the placeholder below with the site's GA4
   measurement ID (G-XXXXXXX). Until then this file does nothing at all. */

(function () {
  'use strict';

  var MEASUREMENT_ID = 'G-MPQFC08CQ0';
  var STORE_KEY = 'site-analytics';
  var loaded = false;

  var ready = MEASUREMENT_ID && MEASUREMENT_ID.indexOf('G-') === 0;

  function choice() {
    try { return window.localStorage.getItem(STORE_KEY); } catch (e) { return null; }
  }
  function remember(value) {
    try { window.localStorage.setItem(STORE_KEY, value); } catch (e) {}
  }
  function forget() {
    try { window.localStorage.removeItem(STORE_KEY); } catch (e) {}
  }

  function loadTag() {
    if (loaded || !ready) return;
    loaded = true;

    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };

    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(MEASUREMENT_ID);
    document.head.appendChild(s);

    // Advertising signals stay off. Only analytics storage is granted, and only
    // because the visitor just said yes to it.
    window.gtag('consent', 'default', {
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied',
      analytics_storage: 'granted'
    });
    window.gtag('js', new Date());
    window.gtag('config', MEASUREMENT_ID, {anonymize_ip: true});
  }

  function dropCookies() {
    var host = window.location.hostname;
    var names = document.cookie ? document.cookie.split(';') : [];
    names.forEach(function (pair) {
      var name = pair.split('=')[0].replace(/^\s+/, '');
      if (name === '_ga' || name === '_gid' || name === '_gat' || name.indexOf('_ga_') === 0) {
        document.cookie = name + '=; Max-Age=0; path=/';
        document.cookie = name + '=; Max-Age=0; path=/; domain=' + host;
        document.cookie = name + '=; Max-Age=0; path=/; domain=.' + host;
      }
    });
  }

  function stopTag() {
    if (ready) window['ga-disable-' + MEASUREMENT_ID] = true;
    dropCookies();
  }

  var bar = document.getElementById('consent');
  var acceptBtn = document.getElementById('consent-accept');
  var rejectBtn = document.getElementById('consent-reject');
  var settingsBtn = document.getElementById('consent-settings');

  function show() { if (bar) bar.hidden = false; }
  function hide() { if (bar) bar.hidden = true; }

  function decide(value) {
    remember(value);
    hide();
    if (value === 'granted') loadTag();
    else stopTag();
  }

  if (ready) {
    if (choice() === 'granted') loadTag();
    else if (choice() !== 'denied') show();
  }

  if (acceptBtn) acceptBtn.addEventListener('click', function () { decide('granted'); });
  if (rejectBtn) rejectBtn.addEventListener('click', function () { decide('denied'); });

  /* Changing your mind: the footer link forgets the answer, stops the tag and
     asks again. */
  if (settingsBtn) {
    settingsBtn.addEventListener('click', function () {
      var was = choice();
      forget();
      if (was === 'granted') stopTag();
      show();
    });
  }
})();
