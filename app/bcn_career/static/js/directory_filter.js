// Hiring across Canada: choosing from a list applies it straight away. Without JavaScript the
// "Show employers" button does the same.
(function () {
  var form = document.querySelector('[data-directory-filters]');
  if (!form) return;
  form.querySelectorAll('select').forEach(function (select) {
    select.addEventListener('change', function () { form.submit(); });
  });
})();
