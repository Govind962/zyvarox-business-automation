/* Direct delivery is explicit: reviewing a message never sends it. */
(() => {
  'use strict';
  const form = document.querySelector('[data-enquiry-form]');
  if (!form) return;
  const review = document.querySelector('.enquiry-review');
  const send = review.querySelector('.send-online');
  const status = review.querySelector('.delivery-status');
  const error = review.querySelector('.delivery-error');
  const receipt = review.querySelector('.delivery-receipt');
  const edit = review.querySelector('.edit-details');
  const reference = form.elements.namedItem('submission-id');
  const label = send.textContent;
  let busy = false, sent = false;

  review.addEventListener('enquiry:review', () => {
    error.hidden = true;
    status.textContent = '';
    if (!reference.value) {
      const id = globalThis.crypto?.randomUUID?.() || `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 12)}`;
      reference.value = `ZYV-${id}`;
    }
  });

  send.addEventListener('click', async () => {
    if (busy || sent) return;
    error.hidden = true;
    if (!navigator.onLine) {
      error.textContent = 'You appear to be offline. Your details are still here. Reconnect and try again, or call our team.';
      error.hidden = false;
      return;
    }
    busy = true;
    send.disabled = edit.disabled = true;
    review.setAttribute('aria-busy', 'true');
    send.textContent = 'Sending…';
    status.textContent = 'Sending your details securely. Please keep this page open.';
    const payload = new URLSearchParams();
    for (const [key, value] of new FormData(form)) payload.append(key, String(value).trim());
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch('/', {
        method: 'POST',
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: payload.toString(),
        signal: controller.signal
      });
      if (!response.ok) throw new Error('Submission was not accepted');
      sent = true;
      for (const selector of ['.form-steps', '.eyebrow', '#review-title', '.review-explanation', '[data-message-preview]', '.delivery-actions', '.alternative-delivery', '.review-tools', '.external-note', '.manual-copy', '.copy-status']) {
        const element = review.querySelector(selector);
        if (element) element.hidden = true;
      }
      receipt.querySelector('.receipt-reference').textContent = `Your reference: ${reference.value}`;
      receipt.hidden = false;
      receipt.focus({preventScroll: true});
      receipt.scrollIntoView({behavior: 'auto', block: 'start'});
    } catch (failure) {
      status.textContent = '';
      error.textContent = failure.name === 'AbortError'
        ? 'We could not confirm delivery before the connection timed out. Your details are preserved. Keep this reference when contacting us: ' + reference.value + '. No automatic retry has been made.'
        : 'We could not confirm delivery. Your details are preserved. Try again when connected, or use WhatsApp, email or phone below.';
      error.hidden = false;
    } finally {
      clearTimeout(timeout);
      busy = false;
      review.removeAttribute('aria-busy');
      if (!sent) {
        send.disabled = edit.disabled = false;
        send.textContent = label;
        send.focus({preventScroll: true});
      }
    }
  });
})();
