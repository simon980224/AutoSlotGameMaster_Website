/* 版型共用行為：角色選單控制（FE-21）、登出（FE-02）、提示與 Loading（FE-23/FE-24）。
   抽屜與下拉由 Bootstrap 的 offcanvas / dropdown 元件處理。 */

const Layout = (() => {
  // 尊重使用者的減少動態偏好設定，直接把動畫時間歸零
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    gsap.globalTimeline.timeScale(1000);
  }

  // role 是 {code, name} 物件：邏輯判斷一律用 code，畫面顯示一律用 name
  function roleCode(role) {
    return role ? role.code : "";
  }

  function roleLabel(role) {
    return role ? role.name : "";
  }

  // 浮動在右下角，不撠動頁面版面
  function showToast(message, isError) {
    const container = document.getElementById("toast-container");
    if (!container) return;

    const toast = document.createElement("div");
    toast.className =
      "toast align-items-center border-0 text-bg-" +
      (isError ? "danger" : "success");
    toast.setAttribute("role", "alert");
    toast.setAttribute("aria-live", "assertive");
    toast.setAttribute("aria-atomic", "true");

    const wrapper = document.createElement("div");
    wrapper.className = "d-flex";

    const body = document.createElement("div");
    body.className = "toast-body";
    body.textContent = message;

    const close = document.createElement("button");
    close.type = "button";
    close.className = "btn-close btn-close-white me-2 m-auto";
    close.setAttribute("data-bs-dismiss", "toast");
    close.setAttribute("aria-label", "關閉");

    wrapper.appendChild(body);
    wrapper.appendChild(close);
    toast.appendChild(wrapper);
    container.appendChild(toast);

    toast.addEventListener("hidden.bs.toast", () => toast.remove());
    new bootstrap.Toast(toast, { delay: 3000 }).show();
  }

  function setLoading(isLoading) {
    const loading = document.getElementById("loading");
    if (loading) loading.hidden = !isLoading;
  }

  function hideModal(modalId) {
    // 回傳 Promise：Bootstrap 不支援堆疊 modal，需要等前一個完全關閉再開下一個
    return new Promise((resolve) => {
      const element = document.getElementById(modalId);
      const modal = element ? bootstrap.Modal.getInstance(element) : null;
      if (!modal) {
        resolve();
        return;
      }
      element.addEventListener("hidden.bs.modal", () => resolve(), {
        once: true,
      });
      modal.hide();
    });
  }

  // 取代 window.confirm：用 Bootstrap modal 呈現，回傳使用者是否確認
  function confirmAction(options) {
    return new Promise((resolve) => {
      const element = document.getElementById("confirm-modal");
      const confirmButton = document.getElementById("confirm-modal-ok");
      document.getElementById("confirm-modal-title").textContent =
        options.title;
      document.getElementById("confirm-modal-message").textContent =
        options.message;
      document.getElementById("confirm-modal-detail").textContent =
        options.detail || "";
      confirmButton.textContent = options.confirmText || "確認";
      confirmButton.className = "btn " + (options.variant || "btn-primary");

      const modal = bootstrap.Modal.getOrCreateInstance(element);
      let confirmed = false;

      function onConfirm() {
        confirmed = true;
        modal.hide();
      }

      confirmButton.addEventListener("click", onConfirm);
      element.addEventListener(
        "hidden.bs.modal",
        () => {
          confirmButton.removeEventListener("click", onConfirm);
          resolve(confirmed);
        },
        { once: true },
      );

      modal.show();
    });
  }

  function statusBadge(isActive) {
    const badge = document.createElement("span");
    badge.className = isActive
      ? "badge text-bg-success"
      : "badge text-bg-secondary";
    badge.textContent = isActive ? "啟用" : "停用";
    return badge;
  }

  function formatDateTime(value) {
    // API 回 ISO 8601，畫面一律顯示 YYYY/MM/DD HH:mm
    if (!value) return "—";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return value;
    const pad = (n) => String(n).padStart(2, "0");
    return (
      `${date.getFullYear()}/${pad(date.getMonth() + 1)}/${pad(date.getDate())}` +
      ` ${pad(date.getHours())}:${pad(date.getMinutes())}`
    );
  }

  function roleBadge(role) {
    const badge = document.createElement("span");
    const code = roleCode(role);
    const style =
      code === "SUPER_ADMIN"
        ? "text-bg-danger"
        : code === "ADMIN"
          ? "text-bg-primary"
          : "text-bg-info";
    badge.className = "badge " + style;
    badge.textContent = roleLabel(role);
    return badge;
  }

  function applyRoleVisibility(user) {
    // 選單隱藏只是 UI 體驗，真正的權限檢查在後端
    const links = document.querySelectorAll("#site-nav [data-role]");
    for (const link of links) {
      const allowed = link.getAttribute("data-role").split(",");
      link.hidden = !allowed.includes(roleCode(user.role));
    }

    const initial = document.getElementById("avatar-initial");
    if (initial)
      initial.textContent =
        user.name.trim().charAt(0) || user.username.charAt(0);
    const name = document.getElementById("account-name");
    if (name) name.textContent = user.name;
    const role = document.getElementById("account-role");
    if (role) role.textContent = roleLabel(user.role);
  }

  function bindLogout() {
    const logoutButton = document.getElementById("logout-button");
    if (!logoutButton) return;
    logoutButton.addEventListener("click", async () => {
      await Api.post("/api/auth/logout");
      navigateTo("/login");
    });
  }

  // 換頁前先淡出再導頁；動畫一律交給 GSAP，不手刻 CSS transition/keyframes
  const PAGE_LEAVE_DURATION = 0.15;
  const PAGE_ENTER_DURATION = 0.2;

  function navigateTo(url) {
    gsap.to(document.body, {
      opacity: 0,
      duration: PAGE_LEAVE_DURATION,
      ease: "power1.out",
      onComplete: () => {
        window.location.href = url;
      },
    });
  }

  function isInternalLink(link) {
    if (!link || link.origin !== window.location.origin) return false;
    if (link.target && link.target !== "_self") return false;
    if (link.hasAttribute("download")) return false;
    if (link.getAttribute("href").startsWith("#")) return false;
    return true;
  }

  // 站內連結一律攔截、淡出後才導頁；bs-toggle 的連結（如 offcanvas 選單開關）不導頁，交給 Bootstrap 處理
  function bindPageTransitions() {
    gsap.from(document.body, { opacity: 0, duration: PAGE_ENTER_DURATION });

    document.addEventListener("click", (event) => {
      if (event.defaultPrevented || event.button !== 0) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)
        return;

      const link = event.target.closest("a[href]");
      if (!link || link.dataset.bsToggle || !isInternalLink(link)) return;

      event.preventDefault();
      navigateTo(link.href);
    });

    // 從瀏覽器上一頁/下一頁的快取回來時，把淡出效果復原，不然畫面會卡在透明
    window.addEventListener("pageshow", (event) => {
      if (event.persisted) gsap.set(document.body, { opacity: 1 });
    });
  }

  bindPageTransitions();

  async function initShell() {
    // 每個頁面載入後都要呼叫；回傳目前使用者，未登入則回 null（Api 已導向登入頁）
    bindLogout();
    if (window.location.pathname === "/login") return null;

    try {
      const user = await Api.get("/api/auth/me");
      applyRoleVisibility(user);
      return user;
    } catch (error) {
      return null;
    }
  }

  return {
    showToast,
    setLoading,
    hideModal,
    confirmAction,
    statusBadge,
    formatDateTime,
    roleBadge,
    roleLabel,
    roleCode,
    initShell,
    navigateTo,
  };
})();
