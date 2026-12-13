/**
 * CafeMS – Shared API Client & Alpine.js Global State Store
 * Provides a centralized fetch wrapper with CSRF injection, unified error parsing,
 * toast notifications, and shared Alpine UI state.
 */

'use strict';

(function () {
  if (window.__cafems_api_loaded__) return;
  window.__cafems_api_loaded__ = true;

  function getCsrfToken() {
    if (window.CafeMS && typeof window.CafeMS.getCsrfToken === 'function') {
      return window.CafeMS.getCsrfToken();
    }
    return document.cookie
      .split('; ')
      .find(row => row.startsWith('csrftoken=') || row.startsWith('cafems_csrftoken='))
      ?.split('=')[1] || '';
  }

  function extractErrorMessage(payload, fallback) {
    if (!payload) return fallback;
    if (payload.error && typeof payload.error === 'object' && payload.error.message) {
      return payload.error.message;
    }
    if (typeof payload.error === 'string') return payload.error;
    if (typeof payload.detail === 'string') return payload.detail;
    if (typeof payload.message === 'string') return payload.message;
    return fallback;
  }

  async function request(url, options = {}) {
    const {
      method = 'GET',
      body = null,
      headers = {},
      notifyOnError = true,
    } = options;

    const finalHeaders = {
      'X-Requested-With': 'XMLHttpRequest',
      ...headers,
    };

    const upperMethod = method.toUpperCase();
    if (!['GET', 'HEAD', 'OPTIONS'].includes(upperMethod)) {
      finalHeaders['X-CSRFToken'] = getCsrfToken();
    }

    let finalBody = body;
    if (body !== null && typeof body === 'object' && !(body instanceof FormData)) {
      finalHeaders['Content-Type'] = 'application/json';
      finalBody = JSON.stringify(body);
    }

    const response = await fetch(url, {
      method: upperMethod,
      headers: finalHeaders,
      body: finalBody,
      credentials: 'same-origin',
    });

    if (response.status === 403) {
      window.location.href = '/accounts/login/?next=' + encodeURIComponent(window.location.pathname);
      throw new Error('Authentication required.');
    }

    const contentType = response.headers.get('content-type') || '';
    const payload = contentType.includes('application/json') ? await response.json().catch(() => null) : null;

    if (!response.ok) {
      const msg = extractErrorMessage(payload, `Request failed (${response.status})`);
      if (notifyOnError && window.ToastManager) {
        window.ToastManager.error(msg);
      }
      const err = new Error(msg);
      err.status = response.status;
      err.payload = payload;
      throw err;
    }

    return payload;
  }

  const api = {
    request,
    get: (url, opts = {}) => request(url, { ...opts, method: 'GET' }),
    post: (url, body, opts = {}) => request(url, { ...opts, method: 'POST', body }),
    patch: (url, body, opts = {}) => request(url, { ...opts, method: 'PATCH', body }),
    del: (url, opts = {}) => request(url, { ...opts, method: 'DELETE' }),
  };

  window.CafeMS = window.CafeMS || {};
  window.CafeMS.api = api;

  document.addEventListener('alpine:init', () => {
    if (!window.Alpine) return;
    window.Alpine.store('ui', {
      loading: false,
      setLoading(state) {
        this.loading = Boolean(state);
      },
    });
  });
})();
