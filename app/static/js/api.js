/* 共用 API 呼叫層：統一處理 CSRF、success/error 包裝與錯誤碼。

   所有對 /api/* 的請求都要走這裡，不要在頁面裡直接用 fetch。
   成功時只回 data 本體；失敗一律 throw error 物件（{code, message}）。 */

const Api = (() => {
  function csrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute('content') : '';
  }

  async function request(url, options) {
    const response = await fetch(url, options);
    let payload = null;
    try {
      payload = await response.json();
    } catch (err) {
      throw { code: 'INTERNAL_ERROR', message: '伺服器回應格式錯誤' };
    }
    if (!response.ok || !payload.success) {
      const error = payload.error || { code: 'INTERNAL_ERROR', message: '未知錯誤' };
      // session 過期或帳號被停用時直接踢回登入頁
      if (error.code === 'UNAUTHORIZED' && window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
      throw error;
    }
    return payload.data;
  }

  function get(url, params) {
    const query = params ? '?' + new URLSearchParams(params).toString() : '';
    return request(url + query, {
      method: 'GET',
      headers: { 'Accept': 'application/json' },
      credentials: 'same-origin',
    });
  }

  function post(url, body) {
    return request(url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        // Flask-WTF 預設接受這個 header 作為 CSRF token
        'X-CSRFToken': csrfToken(),
      },
      credentials: 'same-origin',
      body: JSON.stringify(body || {}),
    });
  }

  return { get, post };
})();
