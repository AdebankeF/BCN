// Skills step (templates/screens/skills.html). A file, not an inline script, for the Content-Security-Policy.
// Enter in "Add a skill" adds it as a chip and stays on the page; only "See my matches" moves on
document.getElementById('add-skills').addEventListener('keydown', function (e) {
  if (e.key !== 'Enter') return;
  e.preventDefault();
  var box = e.target, chips = document.getElementById('skill-chips');
  box.value.split(',').map(function (s) { return s.trim().slice(0, 100); }).filter(Boolean).forEach(function (skill) {
    var label = document.createElement('label');
    label.className = chips.querySelector('label') ? chips.querySelector('label').className
      : 'inline-flex items-center gap-1.5 max-w-full break-words px-3.5 py-2 rounded-full text-sm font-medium border cursor-pointer has-[:checked]:bg-bcn-leaf/15 has-[:checked]:border-bcn-green/40 has-[:checked]:text-bcn-green';
    var input = document.createElement('input');
    input.type = 'checkbox'; input.name = 'added_chip'; input.value = skill; input.checked = true; input.className = 'sr-only';
    var text = document.createElement('span'); text.className = 'min-w-0 break-words'; text.textContent = skill;
    label.append(input, text); chips.append(label);
  });
  box.value = ''; box.required = false;
});
// Chips added this way go in with the typed box
document.querySelector('form').addEventListener('submit', function () {
  var box = document.getElementById('add-skills');
  var added = Array.from(document.querySelectorAll('input[name=added_chip]:checked')).map(function (i) { return i.value; });
  if (added.length) box.value = added.concat(box.value ? [box.value] : []).join(', ');
});
