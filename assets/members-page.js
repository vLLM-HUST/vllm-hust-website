(() => {
  const root = document.querySelector('[data-member-directory]');
  if (!root) return;

  const grid = root.querySelector('[data-member-grid]');
  const search = root.querySelector('[data-member-search]');
  const status = root.querySelector('[data-member-status]');
  const empty = root.querySelector('[data-member-empty]');
  const more = root.querySelector('[data-member-more]');
  let members = [];
  let state = 'loading';
  let verified = "";
  let expanded = false;
  const pageSize = 24;

  const isChinese = () => document.documentElement.lang.toLowerCase().startsWith('zh');
  const copy = () => isChinese()
    ? { profile: 'GitHub 公开主页', visible: '位成员', more: '显示全部成员', noResults: '没有匹配的成员。', failed: '成员数据暂时无法加载。' }
    : { profile: 'Public GitHub profile', visible: 'members', more: 'Show all members', noResults: 'No members match this search.', failed: 'Member data is temporarily unavailable.' };

  const card = (member) => {
    const article = document.createElement('article');
    article.className = 'member-card';

    const avatar = document.createElement('img');
    avatar.className = 'member-avatar';
    avatar.src = member.avatar_url;
    avatar.alt = '';
    avatar.width = 96;
    avatar.height = 96;
    avatar.loading = 'lazy';
    avatar.decoding = 'async';

    const identity = document.createElement('div');
    identity.className = 'member-identity';
    const name = document.createElement('h2');
    name.textContent = member.name || member.login;
    identity.append(name);
    article.append(avatar, identity);
    if (member.bio?.trim()) {
      const bio = document.createElement('p');
      bio.className = 'member-bio';
      bio.textContent = member.bio;
      article.append(bio);
    }

    const profile = document.createElement('a');
    profile.href = member.profile_url;
    profile.target = '_blank';
    profile.rel = 'noopener noreferrer';
    profile.className = 'member-login';
    profile.textContent = `@${member.login} ↗`;
    profile.setAttribute('aria-label', `${member.name || member.login} · ${copy().profile}`);
    if (!member.name || member.login.toLowerCase() === member.name.toLowerCase()) {
      name.replaceChildren(profile);
    } else {
      identity.append(profile);
    }
    return article;
  };

  const render = () => {
    if (state !== 'ready') {
      status.textContent = state === 'error' ? copy().failed : isChinese() ? '正在加载成员…' : 'Loading members…';
      empty.hidden = true;
      if (more) more.hidden = true;
      return;
    }
    const term = (search?.value || '').trim().toLowerCase();
    const filtered = members.filter((member) =>
      [member.login, member.name, member.bio].join(' ').toLowerCase().includes(term)
    );
    const visibleLimit = window.matchMedia('(max-width: 520px)').matches ? 12 : pageSize;
    const visible = term || expanded ? filtered : filtered.slice(0, visibleLimit);
    grid.replaceChildren(...visible.map(card));
    status.textContent = `${visible.length} / ${filtered.length} ${copy().visible}`;
    if (verified) status.textContent += (isChinese() ? ' · 核验快照 ' : ' · Verified snapshot ') + verified;
    if (more) {
      more.hidden = Boolean(term) || expanded || filtered.length <= visibleLimit;
      more.textContent = `${copy().more} (${filtered.length})`;
    }
    empty.hidden = filtered.length !== 0;
    empty.textContent = copy().noResults;
  };

  render();
  fetch(root.dataset.source, { cache: 'no-cache' })
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((payload) => {
      verified = payload.verified_at || '';
      if (!Array.isArray(payload?.members)) throw new Error('Invalid members snapshot');
      members = payload.members;
      root.dataset.ready = 'true';
      state = 'ready';
      render();
    })
    .catch((error) => {
      console.error('[members]', error);
      state = 'error';
      render();
    });

  search?.addEventListener('input', render);
  more?.addEventListener('click', () => {
    expanded = true;
    render();
  });
  window.addEventListener('vllm-hust:langchange', render);
  window.matchMedia('(max-width: 520px)').addEventListener('change', render);
  new MutationObserver(render).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
