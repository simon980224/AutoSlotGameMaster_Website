/* 所屬管理員挑選器：搜尋框 + 下拉選單，會員的新增與編輯共用。

   只列出啟用中的管理員（停用的指派會被後端擋掉）；篩選時直接重建 option，
   不用 option.hidden，因為部分瀏覽器不支援隱藏 option。 */

const ManagerPicker = (() => {
  function create(config) {
    const select = document.getElementById(config.selectId);
    const search = document.getElementById(config.searchId);
    const hint = config.hintId ? document.getElementById(config.hintId) : null;
    const emptyLabel = config.emptyLabel || '（暫不指派）';

    let managers = [];

    function addOption(value, label) {
      const option = document.createElement('option');
      option.value = value;
      option.textContent = label;
      select.appendChild(option);
    }

    function labelOf(manager) {
      return `${manager.name}（${manager.username}）`;
    }

    function render(keyword) {
      const previous = select.value;
      const lowered = (keyword || '').trim().toLowerCase();

      const matched = [];
      for (const manager of managers) {
        const label = labelOf(manager);
        if (!lowered || label.toLowerCase().includes(lowered)) {
          matched.push({ id: manager.id, label: label });
        }
      }

      select.textContent = '';
      addOption('', emptyLabel);
      for (const item of matched) {
        addOption(item.id, item.label);
      }

      // 篩選後若原選擇仍在清單中就保留，否則回到未選狀態
      let keepPrevious = false;
      for (const item of matched) {
        if (item.id === previous) keepPrevious = true;
      }
      select.value = keepPrevious ? previous : '';

      if (hint) {
        hint.textContent = matched.length === 0
          ? '沒有符合的管理員'
          : `共 ${matched.length} 位管理員可選`;
      }
    }

    async function load() {
      const data = await Api.get('/api/admins', { page: 1, page_size: 100, status: 'true' });
      managers = data.items;
      render('');
    }

    function value() {
      return select.value;
    }

    function setValue(managerId) {
      select.value = managerId || '';
    }

    function reset() {
      if (search) search.value = '';
      render('');
    }

    if (search) {
      search.addEventListener('input', (event) => render(event.target.value));
    }

    return { load, render, value, setValue, reset };
  }

  return { create };
})();
