// Header menus (templates/base.html) close on a tap outside them or on Escape.
// A file, not an inline script, for the Content-Security-Policy (core/middleware.py).
document.addEventListener('click', function (e) {
  document.querySelectorAll('details[data-menu][open]').forEach(function (d) { if (!d.contains(e.target)) d.open = false; });
});
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') document.querySelectorAll('details[data-menu][open]').forEach(function (d) { d.open = false; });
});
