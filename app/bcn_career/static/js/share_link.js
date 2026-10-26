// "Share your results" on the results page (templates/screens/results.html). The public link is made
// only when the member asks for it. A file, not an inline script, for the Content-Security-Policy.
const shareBtn = document.getElementById('share-btn');

function csrfToken() {
  const m = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
  return m ? decodeURIComponent(m[1]) : '';
}
function postShare(action) {
  return fetch(shareBtn.dataset.shareUrl, {
    method: 'POST', body: new URLSearchParams({action: action}),
    headers: {'X-CSRFToken': csrfToken()},
  }).then(r => r.json());
}
function say(text, after) {
  document.getElementById('share-text').textContent = text;
  setTimeout(() => { document.getElementById('share-text').textContent = after; }, 2000);
}

if (shareBtn) {
  shareBtn.addEventListener('click', () => postShare('on').then(data => {
    if (!data.url) return;
    navigator.clipboard.writeText(data.url);
    document.getElementById('share-off').classList.remove('hidden');
    say('Link copied!', 'Copy your share link');
  }));
  document.getElementById('share-off').addEventListener('click', () => postShare('off').then(() => {
    document.getElementById('share-off').classList.add('hidden');
    say('Link turned off', 'Share your results');
  }));
}
