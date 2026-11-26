// Forms marked data-submit-once send once. A second tap on a slow connection used to create the
// account with the first tap and show "An account with this email already exists" from the second.
// A file, not an inline script, for the Content-Security-Policy (core/middleware.py).
document.addEventListener('submit', function (e) {
  var form = e.target;
  if (!form.hasAttribute || !form.hasAttribute('data-submit-once')) return;
  if (form.dataset.sent) { e.preventDefault(); return; }
  form.dataset.sent = '1';
  form.querySelectorAll('button[type="submit"]').forEach(function (b) { b.setAttribute('aria-disabled', 'true'); });
  form.setAttribute('aria-busy', 'true');
});
// Coming back with the browser's Back button shows the page from memory: let the form send again.
window.addEventListener('pageshow', function () {
  document.querySelectorAll('form[data-submit-once]').forEach(function (form) {
    delete form.dataset.sent;
    form.removeAttribute('aria-busy');
    form.querySelectorAll('button[type="submit"]').forEach(function (b) { b.removeAttribute('aria-disabled'); });
  });
});
