// The recommendations signup. The form posts into a hidden frame, the way a
// plain HTML form has always been able to, because the answers go to a Google
// Form and there is nothing here to run on a server. The confirmation appears
// only when that frame reports back, so it says the email arrived and nothing
// more than that.
(function () {
  var form = document.getElementById('reco-form');
  if (!form) return;
  var status = document.getElementById('reco-status');
  var sink = document.getElementById('reco-sink');
  var sent = false;

  form.addEventListener('submit', function (e) {
    var field = form.querySelector('input[type="email"]');
    var value = (field && field.value || '').trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value)) {
      e.preventDefault();
      status.textContent = form.getAttribute('data-invalid');
      status.hidden = false;
      if (field) field.focus();
      return;
    }
    sent = true;
    status.textContent = '';
    status.hidden = true;
  });

  if (sink) {
    sink.addEventListener('load', function () {
      if (!sent) return;
      sent = false;
      form.hidden = true;
      status.textContent = form.getAttribute('data-done');
      status.hidden = false;
    });
  }
})();
