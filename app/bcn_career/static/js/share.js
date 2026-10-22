// Share buttons for public pages (templates/components/share_page.html). No inline script, so a CSP can allow it.
document.querySelectorAll('[data-share]').forEach(function (box) {
  var url = box.dataset.shareUrl, text = box.dataset.shareText;
  var status = box.querySelector('[data-share-status]');
  var nativeBtn = box.querySelector('[data-share-native]');
  if (navigator.share) {
    nativeBtn.classList.remove('hidden');
    nativeBtn.classList.add('inline-flex');
    nativeBtn.addEventListener('click', function () {
      navigator.share({ title: document.title, text: text, url: url }).catch(function () {});
    });
  }
  var copyBtn = box.querySelector('[data-share-copy]');
  var label = box.querySelector('[data-share-copy-label]');
  copyBtn.addEventListener('click', function () {
    var done = function () {
      label.textContent = 'Link copied!';
      status.textContent = 'Link copied';
      setTimeout(function () { label.textContent = 'Copy link'; status.textContent = ''; }, 2000);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(url).then(done, function () { window.prompt('Copy this link:', url); });
    } else {
      window.prompt('Copy this link:', url);
    }
  });
});
