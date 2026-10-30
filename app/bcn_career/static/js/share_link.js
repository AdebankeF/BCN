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

if (shareBtn) {
  const box = document.getElementById('share-url');
  const status = document.getElementById('share-status');
  box.addEventListener('focus', () => box.select());
  shareBtn.addEventListener('click', () => postShare('on').then(data => {
    if (!data.url) return;
    box.value = data.url;
    box.classList.remove('hidden');
    document.getElementById('share-off').classList.remove('hidden');
    document.getElementById('share-text').textContent = 'Copy your share link';
    const copied = () => { status.textContent = 'Link copied. Paste it in a message or email.'; };
    const manual = () => { box.focus(); status.textContent = 'Copy the link above, then paste it in a message or email.'; };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(data.url).then(copied, manual);
    } else {
      manual();
    }
  }));
  document.getElementById('share-off').addEventListener('click', () => postShare('off').then(() => {
    document.getElementById('share-off').classList.add('hidden');
    box.classList.add('hidden');
    document.getElementById('share-text').textContent = 'Create a link to share your results';
    status.textContent = 'Link turned off. Anyone who opens it now sees "not found".';
  }));
}
