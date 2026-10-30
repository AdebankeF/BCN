// Talent Pool opt-in (talent/templates/talent/opt_in.html): the questions show only once "join" is ticked.
const cb = document.getElementById('id_join');
const box = document.getElementById('pool-questions');
const sync = () => { box.hidden = !cb.checked; };
cb.addEventListener('change', sync);
sync();
