// Put the App Store or Google Play address in data-store and the button opens it.
document.querySelectorAll('[data-store]').forEach(button => button.onclick = () => {
  if (button.dataset.store) location.href = button.dataset.store;
  else button.closest('section').querySelector('.note').textContent = `Not on ${button.dataset.name || 'the App Store'} yet.`;
});
