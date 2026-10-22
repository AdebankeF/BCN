// Field filter on the "Who's hiring from Canada" page. Without JavaScript every employer stays visible.
(function () {
  var select = document.getElementById('field-filter');
  if (!select) return;
  select.addEventListener('change', function () {
    var want = select.value;
    document.querySelectorAll('[data-section]').forEach(function (section) {
      var shown = 0;
      section.querySelectorAll('[data-employer]').forEach(function (card) {
        var ok = !want || (want === '__nonprofit' ? card.dataset.nonprofit === '1'
                                                  : card.dataset.fields.split('|').indexOf(want) !== -1);
        card.hidden = !ok;
        if (ok) shown++;
      });
      var empty = section.querySelector('[data-empty]');
      if (empty) empty.classList.toggle('hidden', shown > 0);
    });
  });
})();
