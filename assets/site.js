/* Agent Skills — shared frontend (single source of truth).
   Hand-edited in assets/site.js; build_docs.py copies it to docs/site.js.
   Page-specific code (search, tabs, roadmaps data) stays inline per page. */
  var I18N = {
    en: {search_pending:"Checking full-text matches…",install_skill:"Skill",install_language:"Language",install_copy:"After inspecting the exported skill, copy its directory into the project skills folder:",install_no_replace:"The export does not modify your agent settings.",install_this:"Export pytest",matrix_verification:"Verification log",section_nav:"Site sections",target_agent:"Target agent",lesson_language:"Lesson language",install_prereq:"First,",install_sdk:"set up the SDK from a reviewed revision",not_copied:"Not copied. Copy the text manually.",copy_manual:"Copy manually",close_dialog:"Close",skip_content:"Skip to content",matrix_menu:"Menu",matrix_kicker:"Field manual for coding agents",matrix_console:"Skill terminal",matrix_find:"Find a skill",matrix_placeholder:"e.g. pytest, docker, RAG",matrix_go:"Search",matrix_first:"Try a tested lesson",matrix_models:"Model compatibility",matrix_sdk:"SDK install",learn_start:"Start learning →",learn_library:"Learning library",learn_explore:"Explore",skip:"Skip to catalog",nav_catalog:"Catalog",nav_roadmaps:"Roadmaps",nav_guides:"Guides",nav_conveyors:"Conveyors",nav_hire:"Hire me",docs_results:"Docs & maps",nav_stats:"Stats",nav_how:"How it works",soon:"soon",back_top:"Back to top",copied:"Copied: ",copy:"copy",copy_path:"copy path",view_source:"view source",models:"Model families (metadata):",provider_models:"Selected provider models:",model_guide:"Compatibility notes ↗",quality:"Structure",blocks:"Code blocks",sections:"Sections",lines:"Lines",ru_tr:"RU translation",back_catalog:"← Back to catalog",back_roadmaps:"← All roadmaps",journey_levels:"Roadmap levels",journey_steps:"Project steps",back_conveyors:"← All conveyors",back_guides:"← All guides",open_map:"Open full map →",rel_skills:"Related skills →",src:"Source:",words_n:"~{n} words",full_resume:"Full resume →",hire_cta:"Hire me →",copied_btn:"✓ copied",hero_sub:"Give your coding agent a playbook. Find bilingual instructions you can read, reuse or practice in the Academy.",how_t:"How it works",how_s:"— 3 steps, 30 seconds",f1t:"Find",f1d:"Search by task, domain or tag. Every card shows an automated structure score, code blocks and language coverage.",f2t:"Copy",f2d:"One click copies the skill path or install command for your agent.",f3t:"Ship",f3d:"Paste SKILL.md into context. Validate with agent-skills validate.",inst_t:"Install a skill",inst_s:"— export a portable file",cat_t:"Catalog",cat_s:"— {total} skills, {ru} with RU",search_ph:"Search skills by name, domain, or tag…",guides_search_ph:"Search maps by title or track…",search_aria:"Search skills",sort_domain:"Sort: domain",sort_name:"Sort: name",sort_score:"Sort: structure (high→low)",sort_aria:"Sort skills",empty_t:"No skills match your search.",count_t:"{v} matches · {t} skills",rm_t:"IT Roadmaps",rm_s:"{live} live · {total} soon",rm_d:"Choose a project by level, or preview a direction before opening it.",rm_b:"Open roadmaps →",foot_t:"{n} skills · {d} domains",cat_pages:"Catalog pages",prev_page:"Previous",next_page:"Next",keys:"In search: <kbd>Esc</kbd> clears the query.",browse:"Browse skills ↓",st_skills:"Skills",st_ru:"Russian",st_dom:"Domains",st_q:"Quality",stat_t:"Distribution by domain",stat_s:"— click a pill to filter ↓",tab_install:"Install",rm_hd:"Preview a direction, then open the full map for its reading and practice. Resource labels show the language of the linked material."},
    ru: {search_pending:"Проверяем совпадения в тексте…",install_skill:"Навык",install_language:"Язык",install_copy:"Проверьте экспортированный навык и скопируйте его папку в каталог навыков проекта:",install_no_replace:"Экспорт не меняет настройки агента.",install_this:"Экспортировать pytest",matrix_verification:"Журнал проверок",section_nav:"Разделы сайта",target_agent:"Выбор агента",lesson_language:"Язык урока",install_prereq:"Сначала",install_sdk:"установите SDK из проверенной версии",not_copied:"Не скопировано. Скопируйте текст вручную.",copy_manual:"Скопировать вручную",close_dialog:"Закрыть",skip_content:"К содержимому",matrix_menu:"Меню",matrix_kicker:"Полевое руководство для ИИ-агентов",matrix_console:"Терминал навыков",matrix_find:"Найти навык",matrix_placeholder:"Например, pytest, docker, RAG",matrix_go:"Поиск",matrix_first:"Проверенный урок",matrix_models:"Совместимость моделей",matrix_sdk:"Установка SDK",learn_start:"Начать обучение →",learn_library:"Учебная библиотека",learn_explore:"Ещё",skip:"К каталогу",nav_catalog:"Каталог",nav_roadmaps:"Роадмапы",nav_guides:"Гайды",nav_conveyors:"Конвейеры",nav_hire:"Найм",docs_results:"Доки и мапы",nav_stats:"Статистика",nav_how:"Как это работает",soon:"скоро",back_top:"Наверх",copied:"Скопировано: ",copy:"копировать",copy_path:"скопировать путь",view_source:"исходник",models:"Семейства моделей (метаданные):",provider_models:"Избранные модели:",model_guide:"О совместимости ↗",quality:"Структура",blocks:"Блоки кода",sections:"Разделы",lines:"Строк",ru_tr:"Перевод RU",back_catalog:"← Назад в каталог",back_roadmaps:"← Все роадмапы",journey_levels:"Уровни маршрутов",journey_steps:"Этапы проекта",back_conveyors:"← Все конвейеры",back_guides:"← Все гайды",open_map:"Открыть мапу →",rel_skills:"Смежные скиллы →",src:"Источник:",words_n:"~{n} слов",full_resume:"Полное резюме →",hire_cta:"Найм →",copied_btn:"✓ готово",hero_sub:"Дайте своему агенту инструкцию, а не расплывчатый запрос. Выберите навык на русском или английском и закрепите его на практике в Академии.",how_t:"Как это работает",how_s:"— 3 шага, 30 секунд",f1t:"Найди",f1d:"Ищи по задаче, домену или тегу. На карточке есть автоматическая оценка структуры, блоки кода и язык.",f2t:"Скопируй",f2d:"Один клик копирует путь к скиллу или команду установки для твоего агента.",f3t:"Зашипь",f3d:"Вставь SKILL.md в контекст. Проверь через agent-skills validate.",inst_t:"Установка навыка",inst_s:"— экспорт переносимого файла",cat_t:"Каталог",cat_s:"— {total} скиллов, {ru} с RU",search_ph:"Ищи скиллы по имени, домену или тегу…",guides_search_ph:"Ищи мапы по названию или треку…",search_aria:"Поиск скиллов",sort_domain:"Сорт: домен",sort_name:"Сорт: имя",sort_score:"Сорт: оценка структуры",sort_aria:"Сортировка скиллов",empty_t:"Ничего не найдено.",count_t:"Найдено: {v} · Всего навыков: {t}",rm_t:"IT-роадмапы",rm_s:"{live} live · {total} скоро",rm_d:"Выбери проект по уровню или посмотри этапы направления перед стартом.",rm_b:"Открыть роадмапы →",foot_t:"{n} скиллов · {d} доменов",cat_pages:"Страницы каталога",prev_page:"Назад",next_page:"Дальше",keys:"В поиске <kbd>Esc</kbd> очищает запрос.",browse:"Смотреть скиллы ↓",st_skills:"Скиллы",st_ru:"На русском",st_dom:"Домены",st_q:"Качество",stat_t:"По доменам",stat_s:"— клик по пилюле фильтрует ↓",tab_install:"Установка",rm_hd:"Посмотрите обзор направления и откройте полный роадмап: там чтение и практика. Метки у ссылок показывают язык материала."}
  };
  // Legacy metadata is only a family hint, not a tested endpoint or a default.
  document.querySelectorAll('.skill-page-models .model-badge').forEach(function(badge) {
    var families = {opus:'Claude Opus', sonnet:'Claude Sonnet', haiku:'Claude Haiku',
      'gpt-6':'GPT', 'gemini-3':'Gemini', 'glm-5':'GLM'};
    var raw = badge.textContent.trim();
    if (Object.prototype.hasOwnProperty.call(families, raw)) badge.textContent = families[raw];
  });
  var activeUiLanguage;
  var refreshJourney;
  function linkedLanguage() {
    var chosen = new URLSearchParams(location.search).get('lang');
    return (chosen === 'en' || chosen === 'ru') ? chosen : null;
  }
  function lang() {
    var fixed = document.documentElement.dataset.fixedLang;
    if (fixed === 'en' || fixed === 'ru') return fixed;
    if (activeUiLanguage) return activeUiLanguage;
    var linked = linkedLanguage();
    if (linked) return linked;
    try {
      var saved = localStorage.getItem('lang');
      if (saved === 'en' || saved === 'ru') return saved;
    } catch (e) { /* Storage can be blocked independently of the locale. */ }
    return (navigator.language || 'en').slice(0, 2).toLowerCase() === 'ru' ? 'ru' : 'en';
  }
  function usesSiteContentLanguage() {
    return /\/(?:roadmaps|conveyors)\/[a-z0-9-]+\.html$/.test(location.pathname) ||
      /\/(?:roadmaps|conveyors)\.html$/.test(location.pathname) ||
      /\/guides\.html$/.test(location.pathname) || Boolean(document.querySelector('.guide-body[lang]'));
  }
  function setLang(l, initial) {
    if (l !== 'en' && l !== 'ru') return;
    activeUiLanguage = l;
    if (!initial && linkedLanguage()) {
      var url = new URL(location.href);
      url.searchParams.set('lang', l);
      try { history.replaceState(null, '', url); } catch (e) {}
    }
    try { localStorage.setItem('lang', l); } catch (e) {}
    document.documentElement.setAttribute('lang', l);
    document.querySelectorAll('[data-academy-entry]').forEach(function(link) {
      if (!link.dataset.academyOriginal) link.dataset.academyOriginal = link.getAttribute('href');
      link.setAttribute('href', l === 'ru' ? link.dataset.academyEntry : link.dataset.academyOriginal);
    });
    document.querySelectorAll('a[data-journey-link]').forEach(function(link) {
      var target = new URL(link.href);
      target.searchParams.set('lang', l);
      link.href = target.href;
    });
    var D = I18N[l] || I18N.en;
    document.querySelectorAll('[data-i18n]').forEach(function(el) {
      var k = el.getAttribute('data-i18n');
      if (D[k] === undefined) return;
      var v = D[k];
      ['total', 'ru', 'n', 'd', 'v', 't', 'live'].forEach(function(key) {
        if (el.dataset[key] !== undefined) v = v.split('{' + key + '}').join(el.dataset[key]);
      });
      if (el.hasAttribute('data-i18n-html')) el.innerHTML = v; else el.textContent = v;
    });
    document.querySelectorAll('[data-i18n-ph]').forEach(function(el) {
      var v = (D[el.getAttribute('data-i18n-ph')] || '');
      if (v) el.setAttribute('placeholder', v);
    });
    document.querySelectorAll('[data-i18n-aria]').forEach(function(el) {
      var v = D[el.getAttribute('data-i18n-aria')];
      if (v) el.setAttribute('aria-label', v);
    });
    document.querySelectorAll('[data-readme-ru]').forEach(function(a) {
      a.href = l === 'ru' ? a.dataset.readmeRu : a.dataset.readmeEn;
    });
    document.querySelectorAll('.lang-toggle').forEach(function(b) {
      b.textContent = l === 'ru' ? 'EN' : 'РУ';
      b.setAttribute('aria-label', l === 'ru' ? 'EN · Переключить на английский' : 'РУ · Switch to Russian');
    });
    if (usesSiteContentLanguage()) showSkillLang(l, false);
    if (refreshJourney) refreshJourney();
    if (document.documentElement.dataset.siteTheme) applyTheme(document.documentElement.dataset.siteTheme);
    if (!(initial && document.body.classList.contains('catalog-system-fonts'))) {
      if (typeof refreshTrack === 'function') { try { refreshTrack(); } catch (e) {} }
      if (typeof applyFilter === 'function') { try { applyFilter(); } catch (e) {} }
    }
  }
  function toggleLang() { setLang(lang() === 'ru' ? 'en' : 'ru'); }
  function offerManualCopy(text, D) {
    var dialog = document.createElement('dialog');
    if (typeof dialog.showModal !== 'function') return;
    dialog.className = 'copy-manual';
    dialog.setAttribute('aria-label', D.copy_manual);
    var label = document.createElement('label');
    var field = document.createElement('textarea');
    var close = document.createElement('button');
    label.textContent = D.copy_manual;
    field.value = text;
    field.readOnly = true;
    field.rows = 4;
    field.setAttribute('aria-label', D.copy_manual);
    label.appendChild(field);
    close.type = 'button';
    close.className = 'btn-ghost';
    close.textContent = D.close_dialog;
    close.addEventListener('click', function() { dialog.close(); });
    dialog.addEventListener('close', function() { dialog.remove(); });
    dialog.append(label, close);
    document.body.appendChild(dialog);
    try {
      dialog.showModal();
      field.focus();
      field.select();
    } catch (_) { dialog.remove(); }
  }
  async function copyText(text) {
    var ok = false;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
        ok = true;
      }
    } catch (_) {}
    if (!ok) {
      var field;
      var previous = document.activeElement;
      try {
        field = document.createElement('textarea');
        field.value = text;
        field.style.position = 'fixed';
        field.style.opacity = '0';
        document.body.appendChild(field);
        field.select();
        ok = document.execCommand('copy') === true;
      } catch (_) {
        ok = false;
      } finally {
        if (field) field.remove();
        if (previous && typeof previous.focus === 'function') previous.focus({preventScroll: true});
      }
    }
    var D = I18N[lang()] || I18N.en;
    showToast(ok ? D.copied + text : D.not_copied);
    if (!ok) offerManualCopy(text, D);
    return ok;
  }
  async function copyBtn(btn, text) {
    if (btn.dataset.busy) return;
    btn.dataset.busy = '1';
    if (!await copyText(text)) {
      delete btn.dataset.busy;
      return;
    }
    var old = btn.textContent;
    btn.classList.add('copied');
    btn.textContent = btn.classList.contains('card-copy') ? '✓' : (I18N[lang()] || I18N.en).copied_btn;
    setTimeout(function() { btn.classList.remove('copied'); btn.textContent = old; delete btn.dataset.busy; }, 1400);
  }
  function showSkillLang(l, persist) {
    if (persist !== false) { try { localStorage.setItem('skill-lang', l); } catch (e) {} }
    document.querySelectorAll('[data-slang-body]').forEach(function(d) {
      d.hidden = d.getAttribute('data-slang-body') !== l;
    });
    document.querySelectorAll('.lang-tab').forEach(function(b) {
      var active = b.getAttribute('data-slang') === l;
      b.classList.toggle('active', active);
      if (b.hasAttribute('aria-pressed')) b.setAttribute('aria-pressed', String(active));
    });
  }
  function showToast(msg) {
    var t = document.getElementById('toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(t._timer);
    t._timer = setTimeout(function() { t.classList.remove('show'); }, 1800);
  }
  function applyTheme(next) {
    document.documentElement.dataset.siteTheme = next;
    document.body.setAttribute('data-theme', next);
    var light = next === 'light';
    var ru = document.documentElement.lang === 'ru';
    var label = ru ? (light ? 'Включить тёмную тему' : 'Включить светлую тему')
      : (light ? 'Switch to dark theme' : 'Switch to light theme');
    document.querySelectorAll('.theme-toggle').forEach(function(btn) {
      btn.textContent = light ? '☀' : '☾';
      btn.setAttribute('aria-label', label);
      btn.title = label;
    });
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.content = light ? '#f5f8f6' : '#080b0a';
  }
  function toggleTheme() {
    var next = document.documentElement.dataset.siteTheme === 'light' ? 'dark' : 'light';
    applyTheme(next);
    try { localStorage.setItem('theme', next); sessionStorage.removeItem('theme'); } catch (e) {
      try { sessionStorage.setItem('theme', next); } catch (_) {}
    }
  }
  (function() {
    var saved = document.documentElement.dataset.siteTheme;
    if (!saved) {
      try { saved = localStorage.getItem('theme'); } catch (e) {}
      if (!saved) { try { saved = sessionStorage.getItem('theme'); } catch (e) {} }
    }
    if (!document.documentElement.hasAttribute('data-fixed-lang')) setLang(lang(), true);
    applyTheme(saved === 'light' ? 'light' : 'dark');
    var bt = document.getElementById('back-top');
    if (bt) window.addEventListener('scroll', function() { bt.hidden = window.scrollY < 600; }, {passive: true});
    var sl = linkedLanguage();
    if (!sl) {
      try { sl = localStorage.getItem('skill-lang') || localStorage.getItem('lang'); } catch (e) {}
    }
    if (!usesSiteContentLanguage() && (sl === 'ru' || sl === 'en') &&
        document.querySelector('[data-slang-body="ru"]')) showSkillLang(sl, !linkedLanguage());
  })();
  // A reader's own checklist, not an automated result or a server-side account.
  (function () {
    var route = document.querySelector('[data-journey-route]');
    if (!route) return;
    var stages = Array.from(route.querySelectorAll('[data-checkpoint]'));
    var allowed = new Set(stages.map(function (stage) { return stage.dataset.checkpoint; }));
    var core = stages.filter(function (stage) { return stage.dataset.journeyCore === 'true'; });
    if (!core.length) return;
    var key = 'journey-progress:v1:' + route.dataset.journeyRoute;
    var nextLink = route.querySelector('[data-journey-continue]');
    var status = route.querySelector('[data-journey-progress]');
    var marks = Array.from(route.querySelectorAll('[data-journey-mark]'));
    var done = new Set();
    var pending = new Map();
    var stored = true;
    function loadLatest() {
      try {
        var saved = localStorage.getItem(key);
        var parsed = saved ? JSON.parse(saved) : [];
        var latest = new Set(Array.isArray(parsed)
          ? parsed.filter(function (id) { return allowed.has(id); }) : []);
        // Keep local edits that could not yet be written (e.g. quota errors).
        pending.forEach(function (marked, id) {
          if (marked) latest.add(id);
          else latest.delete(id);
        });
        done = latest;
        return true;
      } catch (e) { return false; }
    }
    stored = loadLatest();

    function refresh() {
      var ru = lang() === 'ru';
      var completed = core.filter(function (stage) { return done.has(stage.dataset.checkpoint); }).length;
      var next = core.find(function (stage) { return !done.has(stage.dataset.checkpoint); });
      var extra = !next && stages.find(function (stage) { return !done.has(stage.dataset.checkpoint); });
      var target = next || extra || core[0];
      nextLink.href = '#' + target.id;
      if (next) {
        var n = next.dataset.checkpoint;
        nextLink.textContent = (completed ? (ru ? 'Продолжить: этап ' : 'Continue: step ')
          : (ru ? 'Начать: этап ' : 'Start: step ')) + n;
      } else if (extra) {
        nextLink.textContent = ru ? 'Перейти к углублению' : 'Open the next extension';
      } else {
        nextLink.textContent = ru ? 'Вернуться к первому этапу' : 'Review the first step';
      }
      status.textContent = (ru ? 'Отмечено тобой: ' : 'Marked by you: ') + completed + ' / ' + core.length
        + (ru ? ' основных этапов.' : ' core steps.')
        + (stored ? '' : (ru ? ' Только в этой вкладке.' : ' In this tab only.'));
      status.hidden = false;
      marks.forEach(function (button) {
        var isDone = done.has(button.dataset.journeyMark);
        button.setAttribute('aria-pressed', String(isDone));
        button.textContent = isDone
          ? (ru ? 'Отмечено: готово' : 'Marked complete')
          : (ru ? 'Отметить выполненным' : 'Mark complete');
        button.hidden = false;
      });
    }
    marks.forEach(function (button) {
      button.addEventListener('click', function () {
        var id = button.dataset.journeyMark;
        // Preserve the intent shown on this button even if another tab's
        // storage event has not arrived yet, and merge unrelated latest marks.
        var marked = !done.has(id);
        loadLatest();
        if (marked) done.add(id);
        else done.delete(id);
        pending.set(id, marked);
        try {
          localStorage.setItem(key, JSON.stringify(Array.from(done)));
          pending.clear();
          stored = true;
        } catch (e) { stored = false; }
        refresh();
      });
    });
    function refreshStoredProgress() {
      stored = loadLatest() && pending.size === 0;
      refresh();
    }
    window.addEventListener('storage', function (event) {
      if (event.key === key || event.key === null) refreshStoredProgress();
    });
    window.addEventListener('pageshow', refreshStoredProgress);
    refreshJourney = refresh;
    refresh();
  })();
  // roadmaps strip preview
  (function() {
    var strip = document.getElementById('rm-strip');
    if (!strip || typeof RM_TRACKS === 'undefined') return;
    RM_TRACKS.slice(0, 8).forEach(function(t, i) {
      var a = document.createElement('a');
      a.href = 'roadmaps.html#' + t.slug;
      a.className = 'rm-chip';
      a.style.animationDelay = (i * 60) + 'ms';
      a.innerHTML = '<span class="rm-ico">' + t.icon + '</span>' + t.name
        + (t.status === 'live' ? '<span class="live-pill">live</span>' : '<span class="soon-pill">soon</span>');
      strip.appendChild(a);
    });
    var more = document.createElement('a');
    more.href = 'roadmaps.html';
    more.className = 'rm-chip more';
    more.textContent = '+' + (RM_TRACKS.length - 8) + ' more →';
    strip.appendChild(more);
  })();
  // tabs hash routing + initial filter (index only; guarded elsewhere)
  if (typeof showTab === 'function' && document.querySelector('.tab-btn')) {
    var h = (location.hash || '').replace('#', '');
    if (h === 'dashboard') h = 'stats';
    var hMain = h.split('/')[0];
    var defaultCatalog = document.body.classList.contains('catalog-system-fonts') && (!hMain || hMain === 'catalog');
    if (!defaultCatalog) showTab(['catalog', 'roadmaps', 'guides', 'stats', 'how', 'install'].indexOf(hMain) >= 0 ? hMain : 'catalog');
    if (h.indexOf('roadmaps/') === 0 && typeof showTrack === 'function') {
      var slug = h.split('/')[1];
      var b = document.querySelector('.rm-tab[data-track="' + slug.replace(/"/g, '') + '"]');
      if (b) showTrack(slug, b);
    }
    if (!defaultCatalog && typeof applyFilter === 'function') applyFilter();
  }
  // in-page hash changes (back/forward, shared links) re-route tabs
  window.addEventListener('hashchange', function() {
    if (typeof showTab !== 'function' || !document.querySelector('.tab-btn')) return;
    var h2 = (location.hash || '').replace('#', '');
    if (h2 === 'dashboard') h2 = 'stats';
    var hMain2 = h2.split('/')[0];
    if (['catalog', 'roadmaps', 'guides', 'stats', 'how', 'install'].indexOf(hMain2) >= 0) {
      showTab(hMain2);
      if (h2.indexOf('roadmaps/') === 0 && typeof showTrack === 'function') {
        var slug2 = h2.split('/')[1];
        var b2 = document.querySelector('.rm-tab[data-track="' + slug2.replace(/"/g, '') + '"]');
        if (b2) showTrack(slug2, b2);
      }
    }
  });
  // reveal on scroll + stagger cards
  (function() {
    var io = new IntersectionObserver(function(entries) {
      entries.forEach(function(e) {
        if (e.isIntersecting) {
          e.target.classList.add('in');
          if (e.target.classList.contains('cards')) {
            Array.prototype.forEach.call(e.target.children, function(c, i) {
              c.style.transitionDelay = Math.min(i * 30, 600) + 'ms';
              c.classList.add('in');
            });
          }
          io.unobserve(e.target);
        }
      });
    }, {threshold: 0.08});
    var catalog = document.body.classList.contains('catalog-system-fonts');
    document.querySelectorAll(catalog ? '.reveal' : '.reveal, .cards').forEach(function(el) { io.observe(el); });
    if (!catalog) document.querySelectorAll('.card').forEach(function(c) { c.classList.add('reveal'); });
  })();
