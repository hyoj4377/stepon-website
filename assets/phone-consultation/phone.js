/* Phone-only consultation: no form, message template, storage, tracking or network API. */
(function () {
  'use strict';
  if (window.StepOnPhoneConsult) return;
  const PHONE = '010-4377-6964';
  const URI = 'tel:01043776964';
  const mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const labels = {
    general: mobile ? '전화 상담하기' : '상담 번호 확인',
    trial: mobile ? '무료 시강 전화 상담' : '무료 시강 상담 번호',
    visit: mobile ? '방문과외 전화 상담' : '방문과외 상담 번호',
    online: mobile ? '화상과외 전화 상담' : '화상과외 상담 번호'
  };
  document.querySelectorAll('a[data-phone-consult],a[data-consult]').forEach(link => {
    link.href = URI;
    link.removeAttribute('target');
    const kind = link.dataset.phoneKind || 'general';
    const label = link.querySelector('[data-phone-label]');
    if (label) label.textContent = labels[kind];
    link.setAttribute('aria-label', labels[kind]);
  });
  function scopeFor(element) {
    return element.closest('[data-phone-scope]') || document.getElementById('phone-consultation');
  }
  function announce(scope, text) {
    const status = scope.querySelector('[data-phone-status]');
    if (status) status.textContent = text;
  }
  function selectNumber(scope) {
    const text = scope.querySelector('[data-phone-number]');
    const range = document.createRange();
    range.selectNodeContents(text);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
  }
  async function copyNumber(button) {
    const scope = scopeFor(button);
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(PHONE);
      } else {
        selectNumber(scope);
        if (!document.execCommand('copy')) throw new Error('Manual copy required');
      }
      announce(scope, '상담 번호를 복사했습니다.');
    } catch (_) {
      selectNumber(scope);
      announce(scope, '자동 복사를 사용할 수 없습니다. 선택된 번호를 길게 누르거나 Ctrl+C로 복사해 주세요.');
    }
  }
  document.addEventListener('click', event => {
    const copy = event.target.closest('[data-phone-copy]');
    if (copy) { event.preventDefault(); copyNumber(copy); return; }
    const link = event.target.closest('a[href^="tel:"]');
    if (!link) return;
    const navigationToggle = document.querySelector('.menu-toggle');
    if (link.closest('#navigation') && navigationToggle && navigationToggle.getAttribute('aria-expanded') === 'true') navigationToggle.click();
    if (!mobile) {
      event.preventDefault();
      const scope = scopeFor(link);
      if (!link.closest('.stepon-floating')) {
        scope.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'center' });
      }
      scope.querySelector('[data-phone-copy]').focus({ preventScroll: true });
      announce(scope, '번호를 확인하거나 복사해 휴대전화에서 연락해 주세요.');
    }
    // Do not let legacy section-scroll handlers interpret a telephone URI.
    event.stopImmediatePropagation();
  }, true);
  window.StepOnPhoneConsult = Object.freeze({ phone: PHONE, uri: URI, mobile });
})();
