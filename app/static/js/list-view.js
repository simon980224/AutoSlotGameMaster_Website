/* 列表頁共用邏輯：查詢、狀態篩選、分頁、空狀態與表格列元件。

   會員與管理員兩個列表頁只差在欄位與操作，其餘行為完全相同，因此集中在這裡。
   新增列表頁時只需提供 renderRow()，不要再自己寫分頁或查詢。

   所有儲存格一律用 textContent 寫入，不用 innerHTML 塞資料，避免 XSS。 */

const ListView = (() => {
  function textCell(row, text) {
    const cell = document.createElement('td');
    cell.textContent = text;
    row.appendChild(cell);
    return cell;
  }

  function nodeCell(row, node) {
    const cell = document.createElement('td');
    cell.appendChild(node);
    row.appendChild(cell);
    return cell;
  }

  function icon(iconClass) {
    const element = document.createElement('i');
    element.className = iconClass;
    return element;
  }

  function iconButton(iconClass, label, onClick, variant) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn ' + (variant || 'btn-outline-secondary');
    button.title = label;
    button.setAttribute('aria-label', label);
    button.appendChild(icon(iconClass));
    button.addEventListener('click', onClick);
    return button;
  }

  function iconLink(iconClass, label, href) {
    const link = document.createElement('a');
    link.className = 'btn btn-outline-secondary';
    link.href = href;
    link.title = label;
    link.setAttribute('aria-label', label);
    link.appendChild(icon(iconClass));
    return link;
  }

  function actionCell(row, buttons) {
    const group = document.createElement('div');
    group.className = 'btn-group btn-group-sm float-end';
    for (const button of buttons) {
      group.appendChild(button);
    }
    return nodeCell(row, group);
  }

  /**
   * config: { endpoint, tbodyId, columnCount, emptyText, renderRow(item) -> <tr>, pageSize }
   * 需要的 DOM id 依慣例固定（由 users/partials/list.html 的 macro 產生）：
   * search-form / search-keyword / search-status / prev-page / next-page / pagination-info
   */
  function create(config) {
    const state = { page: 1, pageSize: config.pageSize || 20, search: '', status: '' };

    function element(id) {
      return document.getElementById(id);
    }

    function renderEmpty(tbody) {
      const row = document.createElement('tr');
      const cell = document.createElement('td');
      cell.colSpan = config.columnCount;
      cell.className = 'text-center text-secondary py-4';
      cell.textContent = config.emptyText;
      row.appendChild(cell);
      tbody.appendChild(row);
    }

    function updatePager(data) {
      const lastPage = Math.max(1, Math.ceil(data.total / data.page_size));
      element('pagination-info').textContent =
        `第 ${data.page} / ${lastPage} 頁，共 ${data.total} 筆`;
      element('prev-page').disabled = data.page <= 1;
      element('next-page').disabled = data.page >= lastPage;
    }

    async function load() {
      Layout.setLoading(true);
      try {
        const data = await Api.get(config.endpoint, {
          page: state.page,
          page_size: state.pageSize,
          search: state.search,
          status: state.status,
        });

        const tbody = element(config.tbodyId);
        tbody.textContent = '';
        if (data.items.length === 0) {
          renderEmpty(tbody);
        } else {
          for (const item of data.items) {
            tbody.appendChild(config.renderRow(item));
          }
        }
        updatePager(data);
      } catch (error) {
        Layout.showToast(error.message, true);
      } finally {
        Layout.setLoading(false);
      }
    }

    function bind() {
      element('search-form').addEventListener('submit', (event) => {
        event.preventDefault();
        state.search = element('search-keyword').value.trim();
        state.status = element('search-status').value;
        state.page = 1;
        load();
      });

      element('prev-page').addEventListener('click', () => {
        if (state.page <= 1) return;
        state.page -= 1;
        load();
      });

      element('next-page').addEventListener('click', () => {
        state.page += 1;
        load();
      });
    }

    function reloadFirstPage() {
      // 新增資料後使用；排序是建立時間倒序，新資料一定在第一頁
      state.page = 1;
      return load();
    }

    bind();
    return { state, load, reloadFirstPage };
  }

  return { create, textCell, nodeCell, actionCell, iconButton, iconLink };
})();
