const BACKEND_URL = window.BACKEND_URL || "";

function backendUrl(path) {
  return path.startsWith("/posts/") || path.startsWith("/teachers/")
    ? `/page${path}`
    : path;
}

window.apiGet = async function apiGet(path) {
  let response;
  try {
    response = await fetch(`${BACKEND_URL}${path}`, {
      credentials: "include",
      headers: { Accept: "application/json" },
      signal: AbortSignal.timeout(120000),
    });
  } catch (error) {
    if (error.name === "TimeoutError" || error.name === "AbortError") {
      throw new Error("The server took too long to respond. Please try again.");
    }
    throw new Error("The server is temporarily unavailable. Please try again.");
  }
  if (!response.ok) {
    throw new Error(`Backend request failed: ${response.status}`);
  }
  if (!response.headers.get("content-type")?.includes("application/json")) {
    throw new Error("The server returned an unexpected response. Please try again.");
  }
  return response.json();
};

window.apiSubmit = async function apiSubmit(path, formData) {
  let response;
  try {
    response = await fetch(`${BACKEND_URL}${path}`, {
      method: "POST",
      body: formData,
      credentials: "include",
      headers: { Accept: "application/json" },
      signal: AbortSignal.timeout(120000),
    });
  } catch (error) {
    if (error.name === "TimeoutError" || error.name === "AbortError") {
      throw new Error("The server took too long to respond. Please try again.");
    }
    throw new Error("The server is temporarily unavailable. Please try again.");
  }
  if (!response.ok) {
    const isJson = response.headers.get("content-type")?.includes("application/json");
    const body = isJson ? await response.json() : null;
    throw new Error(body?.detail || `Backend request failed: ${response.status}`);
  }
  return response.redirected ? null : response.json().catch(() => null);
};

async function loadHomeNews() {
  const content = document.querySelector("#home-news-content");
  if (!content) return;

  content.setAttribute("aria-busy", "true");
  content.innerHTML = '<div class="empty-state" role="status"><span class="empty-icon">◌</span><p>Хабарҳо бор шуда истодаанд…</p></div>';

  try {
    const { news } = await window.apiGet("/api/home");
    if (!Array.isArray(news)) {
      throw new Error("The server returned an invalid news response.");
    }

    content.replaceChildren();
    if (news.length === 0) {
      content.innerHTML = '<div class="empty-state"><span class="empty-icon">✳</span><p data-i18n="no_news">Ҳоло хабар нашр нашудааст.</p></div>';
      setLanguage(localStorage.getItem("faculty-language") || "tg");
      return;
    }

    const grid = document.createElement("div");
    grid.className = "post-grid";
    news.forEach((post, index) => {
      const card = document.createElement("a");
      card.className = "post-card";
      card.href = `/posts/${encodeURIComponent(post.id)}`;

      if (post.image_url) {
        const image = document.createElement("img");
        image.src = backendUrl(post.image_url);
        image.alt = "";
        card.append(image);
      } else {
        const placeholder = document.createElement("div");
        placeholder.className = "post-placeholder";
        const label = document.createElement("span");
        label.textContent = `NEWS / ${String(index + 1).padStart(2, "0")}`;
        const mark = document.createElement("b");
        mark.textContent = "Ф";
        placeholder.append(label, mark);
        card.append(placeholder);
      }

      const copy = document.createElement("div");
      copy.className = "post-card-copy";
      const date = document.createElement("small");
      date.textContent = post.created_at || "";
      const title = document.createElement("h3");
      title.textContent = post.title;
      if (post.summary) {
        const summary = document.createElement("p");
        summary.className = "post-summary";
        summary.textContent = post.summary;
        copy.append(date, title, summary);
      } else {
        copy.append(date, title);
      }
      const readMore = document.createElement("span");
      readMore.className = "read-more";
      readMore.dataset.i18n = "read_more";
      readMore.textContent = "Муфассал →";
      copy.append(readMore);
      card.append(copy);
      grid.append(card);
    });
    content.append(grid);
    setLanguage(localStorage.getItem("faculty-language") || "tg");
  } catch (error) {
    const message = document.createElement("p");
    message.textContent = error.message;
    const retry = document.createElement("button");
    retry.className = "button button-dark";
    retry.type = "button";
    retry.textContent = "Аз нав кӯшиш кардан";
    retry.addEventListener("click", loadHomeNews);
    const state = document.createElement("div");
    state.className = "empty-state";
    state.setAttribute("role", "alert");
    state.append(message, retry);
    content.replaceChildren(state);
  } finally {
    content.setAttribute("aria-busy", "false");
  }
}

const translations = {
  tg: {
    university: "Донишгоҳи байналмилалии сайёҳӣ ва соҳибкории Тоҷикистон",
    faculty_name: "Факултети соҳибкорӣ ва менеҷменти байналмилалӣ",
    home: "Асосӣ", nav_menu: "Меню", nav_about: "Маълумоти умумӣ",
    nav_learning: "Раванди таълим", nav_science: "Илм ва инноватсия",
    nav_student_life: "Барои донишҷӯён",
    leadership: "Роҳбарият", about_faculty: "Дар бораи факултет", departments: "Кафедраҳо", specialties: "Ихтисосҳо", schedule: "Ҷадвали дарсҳо",
    exams: "Ҷадвали имтиҳонҳо", ratings: "Ҷадвали рейтинг", articles: "Мақолаҳои илмӣ",
    teacher_portal: "Кабинети омӯзгор", admin_portal: "Панели идоракунӣ",
    quick_links: "Дастрасии зуд", quick_schedule_text: "Дарсҳо аз рӯи гурӯҳ",
    quick_exams_text: "Сана ва вақти имтиҳон", quick_ratings_text: "Натиҷаҳои донишҷӯён",
    quick_specialties_text: "Самтҳои таҳсил",
    home_eyebrow: "ФАКУЛТЕТИ СОҲИБКОРӢ ВА МЕНЕҶМЕНТИ БАЙНАЛМИЛАЛӢ",
    home_title: "Соҳибкорӣ ва <span>менеҷменти байналмилалӣ</span>",
    home_intro: "Ҷадвалҳо, маълумоти таълимӣ ва навгониҳои факултет — дар як ҷо.",
    home_specialties_cta: "Дидани ихтисосҳо <span aria-hidden=\"true\">↗</span>",
    home_schedule_cta: "Ҷадвали дарсҳо",
    home_quick_kicker: "БАХШҲОИ АСОСӢ", home_stats_kicker: "МАЪЛУМОТИ ФАКУЛТЕТ",
    home_stats_title: "Факултет дар рақамҳо",
    home_stats_intro: "Нигоҳи кӯтоҳ ба ҷомеаи таълимӣ ва самтҳои асосии факултет.",
    home_students_label: "донишҷӯ", home_teachers_label: "омӯзгор",
    home_specialties_label: "ихтисос", home_degrees_label: "омӯзгор бо унвони илмӣ",
    exams_text: "Аввал ихтисосро интихоб кунед, баъд ҷадвалро бинед.",
    ratings_text: "Аввал ихтисосро интихоб кунед, баъд ҷадвалро бинед.",
    news: "Хабарҳо", announcements: "Эълонҳо", login: "Воридшавӣ",
    footer_note: "Омӯзиш. Рушд. Имкониятҳои нав.", contact: "Тамос",
    contact_details: "Маълумоти тамос", rights: "Ҳамаи ҳуқуқҳо ҳифз шудаанд",
    latest_news: "НАВИГАРИҲО", all_news: "Ҳамаи хабарҳо", read_more: "Муфассал →",
    no_news: "Ҳоло хабар нашр нашудааст.", important: "МУҲИМ",
    stay_updated: "Аз эълонҳо бохабар бошед",
    stay_updated_text: "Маълумоти тоза дар бораи ҳаёти донишҷӯӣ ва чорабиниҳо.",
    view_announcements: "Дидани эълонҳо"
  },
  ru: {
    university: "Международный университет туризма и предпринимательства Таджикистана",
    faculty_name: "Факультет предпринимательства и международного менеджмента",
    home: "Главная", nav_menu: "Меню", nav_about: "Общая информация",
    nav_learning: "Учебный процесс", nav_science: "Наука и инновации",
    nav_student_life: "Для студентов",
    leadership: "Руководство", about_faculty: "О факультете", departments: "Кафедры", specialties: "Специальности",
    schedule: "Расписание", exams: "Расписание экзаменов", ratings: "Расписание рейтинга", articles: "Научные статьи",
    teacher_portal: "Кабинет преподавателя", admin_portal: "Панель администратора",
    quick_links: "Быстрый доступ", quick_schedule_text: "Расписание по группам",
    quick_exams_text: "Даты и время экзаменов", quick_ratings_text: "Результаты студентов",
    quick_specialties_text: "Направления обучения",
    home_eyebrow: "ФАКУЛЬТЕТ ПРЕДПРИНИМАТЕЛЬСТВА И МЕЖДУНАРОДНОГО МЕНЕДЖМЕНТА",
    home_title: "Предпринимательство и <span>международный менеджмент</span>",
    home_intro: "Расписания, учебная информация и новости факультета — в одном месте.",
    home_specialties_cta: "Специальности <span aria-hidden=\"true\">↗</span>",
    home_schedule_cta: "Расписание занятий",
    home_quick_kicker: "ОСНОВНЫЕ РАЗДЕЛЫ", home_stats_kicker: "О ФАКУЛЬТЕТЕ",
    home_stats_title: "Факультет в цифрах",
    home_stats_intro: "Краткий обзор факультета и его образовательного сообщества.",
    home_students_label: "студентов", home_teachers_label: "преподавателей",
    home_specialties_label: "специальностей", home_degrees_label: "преподавателей с учёной степенью",
    exams_text: "Сначала выберите специальность, затем откройте расписание.",
    ratings_text: "Сначала выберите специальность, затем откройте расписание рейтинга.",
    news: "Новости", announcements: "Объявления", login: "Войти",
    footer_note: "Образование. Развитие. Новые возможности.", contact: "Контакты",
    contact_details: "Контактная информация", rights: "Все права защищены",
    latest_news: "НОВОСТИ", all_news: "Все новости", read_more: "Подробнее →",
    no_news: "Новостей пока нет.", important: "ВАЖНО",
    stay_updated: "Будьте в курсе объявлений",
    stay_updated_text: "Актуальная информация о студенческой жизни и мероприятиях.",
    view_announcements: "Смотреть объявления"
  },
  en: {
    university: "International University of Tourism and Entrepreneurship of Tajikistan",
    faculty_name: "Faculty of Entrepreneurship and International Management",
    home: "Home", nav_menu: "Menu", nav_about: "General information",
    nav_learning: "Learning", nav_science: "Science and innovation",
    nav_student_life: "For students",
    leadership: "Leadership", about_faculty: "About the faculty", departments: "Departments", specialties: "Specialties",
    schedule: "Class schedule", exams: "Exam schedule", ratings: "Rating schedule", articles: "Scientific articles",
    teacher_portal: "Teacher portal", admin_portal: "Admin panel",
    quick_links: "Quick access", quick_schedule_text: "Classes by study group",
    quick_exams_text: "Exam dates and times", quick_ratings_text: "Student results",
    quick_specialties_text: "Study programs",
    home_eyebrow: "FACULTY OF ENTREPRENEURSHIP AND INTERNATIONAL MANAGEMENT",
    home_title: "Entrepreneurship and <span>International Management</span>",
    home_intro: "Schedules, academic information, and faculty news — all in one place.",
    home_specialties_cta: "Explore specialties <span aria-hidden=\"true\">↗</span>",
    home_schedule_cta: "Class schedule",
    home_quick_kicker: "KEY SECTIONS", home_stats_kicker: "ABOUT THE FACULTY",
    home_stats_title: "The faculty at a glance",
    home_stats_intro: "A brief overview of the faculty and its academic community.",
    home_students_label: "students", home_teachers_label: "faculty members",
    home_specialties_label: "study programs", home_degrees_label: "faculty with academic degrees",
    exams_text: "Choose a specialty first, then open its schedule.",
    ratings_text: "Choose a specialty first, then open its rating schedule.",
    news: "News", announcements: "Announcements", login: "Sign in",
    footer_note: "Learn. Grow. Find new opportunities.", contact: "Contact",
    contact_details: "Contact details", rights: "All rights reserved",
    latest_news: "LATEST UPDATES", all_news: "All news", read_more: "Read more →",
    no_news: "No news has been published yet.", important: "IMPORTANT",
    stay_updated: "Stay up to date",
    stay_updated_text: "The latest information on student life and events.",
    view_announcements: "View announcements"
  }
};

function setLanguage(language) {
  const dictionary = translations[language] || translations.tg;
  document.documentElement.lang = language;
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const text = dictionary[element.dataset.i18n];
    if (text) element.innerHTML = text;
  });
  localStorage.setItem("faculty-language", language);
}

const languageSelect = document.querySelector("#language-select");
if (languageSelect) {
  languageSelect.value = localStorage.getItem("faculty-language") || "tg";
  languageSelect.addEventListener("change", () => setLanguage(languageSelect.value));
  setLanguage(languageSelect.value);
}

function bindLoginRoleTabs(root = document) {
  root.querySelectorAll(".login-role-tab").forEach((tab) => {
    if (tab.dataset.roleTabBound === "true") return;
    tab.dataset.roleTabBound = "true";
    tab.addEventListener("click", () => {
      const role = tab.dataset.loginRole;
      const tabContainer = tab.closest(".login-card") || root;
      tabContainer.querySelectorAll(".login-role-tab").forEach((item) => {
        const active = item === tab;
        item.classList.toggle("active", active);
        item.setAttribute("aria-selected", String(active));
      });
      tabContainer.querySelectorAll(".login-role-panel").forEach((panel) => {
        panel.hidden = panel.dataset.loginPanel !== role;
      });
    });
  });
}

bindLoginRoleTabs();

const themeButton = document.querySelector(".theme-toggle");
const savedTheme = localStorage.getItem("faculty-theme");
if (savedTheme === "dark") document.documentElement.dataset.theme = "dark";
if (themeButton) {
  themeButton.querySelector(".theme-icon").textContent =
    document.documentElement.dataset.theme === "dark" ? "☀" : "☾";
  themeButton.addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    localStorage.setItem("faculty-theme", dark ? "dark" : "light");
    themeButton.querySelector(".theme-icon").textContent = dark ? "☀" : "☾";
  });
}

const menuToggle = document.querySelector(".menu-toggle");
if (menuToggle) {
  menuToggle.addEventListener("click", () => {
    const open = document.body.classList.toggle("menu-open");
    menuToggle.setAttribute("aria-expanded", String(open));
  });
}

function closeMenus() {
  document.body.classList.remove("menu-open");
  menuToggle?.setAttribute("aria-expanded", "false");
  document.querySelectorAll(".nav-group[open], .access-menu[open]").forEach((menu) => {
    menu.open = false;
  });
}

document.querySelectorAll(".department-picker").forEach((departmentSelect) => {
  const specialtySelect = departmentSelect.form.querySelector(".specialty-picker");
  if (!specialtySelect) return;
  const groupSelect = departmentSelect.form.querySelector(".group-picker");
  const updateSpecialties = () => {
    [...specialtySelect.options].forEach((option) => {
      option.hidden = option.dataset.department !== departmentSelect.value;
    });
    const selected = specialtySelect.selectedOptions[0];
    if (!selected || selected.dataset.department !== departmentSelect.value) {
      specialtySelect.selectedIndex = [...specialtySelect.options].findIndex(
        (option) => option.dataset.department === departmentSelect.value
      );
    }
    updateGroups();
  };
  const updateGroups = () => {
    if (!groupSelect) return;
    const selectedGroup = groupSelect.value;
    const groupMode = specialtySelect.selectedOptions[0]?.dataset.groupMode;
    const groups = groupMode === "single"
      ? [["all", "Як гурӯҳ"]]
      : [["А", "А"], ["Б", "Б"]];
    groupSelect.replaceChildren(
      ...groups.map(([value, label]) => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = label;
        return option;
      })
    );
    groupSelect.value = groups.some(([value]) => value === selectedGroup)
      ? selectedGroup
      : groups[0][0];
  };
  departmentSelect.addEventListener("change", updateSpecialties);
  specialtySelect.addEventListener("change", updateGroups);
  updateSpecialties();
  updateGroups();
});

document.querySelectorAll(".group-mode-picker").forEach((modeSelect) => {
  const groupSelect = modeSelect.form.querySelector(".group-picker");
  if (!groupSelect) return;
  const updateGroups = () => {
    const groups = modeSelect.value === "single"
      ? [["all", "Як гурӯҳ"]]
      : [["А", "А"], ["Б", "Б"]];
    groupSelect.replaceChildren(
      ...groups.map(([value, label]) => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = label;
        return option;
      })
    );
  };
  modeSelect.addEventListener("change", updateGroups);
  updateGroups();
});

const year = document.querySelector("#year");
if (year) year.textContent = new Date().getFullYear();

const appMain = document.querySelector("main");
const homeMarkup = appMain?.innerHTML;
const homeTitle = document.title;
let activePageRequest;

function showPageLoading() {
  appMain.innerHTML = '<section class="section container"><div class="empty-state" role="status"><span class="empty-icon">◌</span><p>Саҳифа бор шуда истодааст…</p><p>Лутфан интизор шавед.</p></div></section>';
  appMain.setAttribute("aria-busy", "true");
}

function showPageError() {
  const state = document.createElement("div");
  state.className = "empty-state";
  state.setAttribute("role", "alert");
  const message = document.createElement("p");
  message.textContent = "Сервер ҳоло ҷавоб намедиҳад. Лутфан аз нав кӯшиш кунед.";
  const retry = document.createElement("button");
  retry.className = "button button-dark";
  retry.type = "button";
  retry.textContent = "Аз нав кӯшиш кардан";
  retry.addEventListener("click", () => {
    navigateTo(window.location.href, false);
  });
  state.append(message, retry);
  appMain.replaceChildren(state);
  appMain.setAttribute("aria-busy", "false");
}

function preparePageMain(pageMain) {
  pageMain.querySelectorAll('img[src^="/posts/"], img[src^="/teachers/"]').forEach((image) => {
    image.src = backendUrl(image.getAttribute("src"));
  });
  pageMain.querySelectorAll('form[method="post"][action^="/"]').forEach((form) => {
    const action = new URL(form.action, window.location.origin);
    if (action.origin !== window.location.origin) return;
    let pathname = action.pathname;
    while (pathname.startsWith("/action/")) {
      pathname = pathname.slice("/action".length);
    }
    form.action = `/action${pathname}${action.search}`;
  });
}

async function fetchPage(path, signal) {
  let lastError;
  for (let attempt = 0; attempt < 10; attempt += 1) {
    if (signal.aborted) throw signal.reason;
    try {
      const response = await fetch(`/page${path}`, {
        credentials: "include",
        headers: { Accept: "text/html" },
        cache: "no-store",
        signal,
      });
      if (response.status >= 400 && response.status < 500) {
        throw new Error(`Page request failed: ${response.status}`);
      }
      if (response.ok && response.headers.get("content-type")?.includes("text/html")) {
        const html = await response.text();
        const page = new DOMParser().parseFromString(html, "text/html");
        const pageMain = page.querySelector("main");
        if (pageMain && page.querySelector(".site-header")) return page;
        lastError = new Error("The server returned a page that is not ready.");
      } else {
        lastError = new Error(`Page request failed: ${response.status}`);
      }
    } catch (error) {
      if (signal.aborted) throw error;
      if (error.message.startsWith("Page request failed: 4")) throw error;
      lastError = error;
    }
    if (attempt < 9) {
      await new Promise((resolve) => setTimeout(resolve, Math.min(1000 * 2 ** attempt, 12000)));
    }
  }
  throw lastError || new Error("The server did not return a page.");
}

async function navigateTo(href, addHistory) {
  const target = new URL(href, window.location.origin);
  if (target.origin !== window.location.origin || !appMain) return;
  closeMenus();
  const destination = `${target.pathname}${target.search}${target.hash}`;
  if (addHistory) window.history.pushState({}, "", destination);
  activePageRequest?.abort();

  if (target.pathname === "/") {
    appMain.innerHTML = homeMarkup;
    appMain.setAttribute("aria-busy", "false");
    document.title = homeTitle;
    window.scrollTo(0, 0);
    loadHomeNews();
    return;
  }

  const controller = new AbortController();
  activePageRequest = controller;
  showPageLoading();

  try {
    const page = await fetchPage(`${target.pathname}${target.search}`, controller.signal);
    if (controller.signal.aborted) return;
    const pageMain = page.querySelector("main");
    preparePageMain(pageMain);
    appMain.innerHTML = pageMain.innerHTML;
    appMain.setAttribute("aria-busy", "false");
    bindLoginForms(appMain);
    bindLoginRoleTabs(appMain);
    document.title = page.title || "Факултети соҳибкорӣ";
    setLanguage(localStorage.getItem("faculty-language") || "tg");
    if (target.hash) {
      document.querySelector(target.hash)?.scrollIntoView();
    } else {
      window.scrollTo(0, 0);
    }
  } catch (error) {
    if (controller.signal.aborted) return;
    showPageError();
  }
}

function bindLoginForms(root = appMain) {
  root.querySelectorAll(
    'form[action="/action/admin/login"], form[action="/action/teachers/login"], '
    + 'form[action="/admin/login"], form[action="/teachers/login"]'
  ).forEach((form) => {
    if (form.dataset.asyncBound === "true") return;
    form.dataset.asyncBound = "true";
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const submitButton = form.querySelector('[type="submit"]');
      if (submitButton) submitButton.disabled = true;

      try {
        const destination = form.action.includes("/admin/login") ? "/admin" : "/teachers/dashboard";
        const response = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          credentials: "include",
          headers: { Accept: "text/html" },
          redirect: "follow",
        });
        const html = await response.text();
        let page = new DOMParser().parseFromString(html, "text/html");
        let pageMain = page.querySelector("main");
        if (response.ok && response.redirected) {
          page = await fetchPage(destination, new AbortController().signal);
          pageMain = page.querySelector("main");
        }

        if (response.ok && pageMain && pageMain.querySelector(".admin-section")) {
          preparePageMain(pageMain);
          window.history.pushState({}, "", destination);
          appMain.innerHTML = pageMain.innerHTML;
          appMain.setAttribute("aria-busy", "false");
          document.title = page.title || "Панели идоракунӣ";
          setLanguage(localStorage.getItem("faculty-language") || "tg");
          window.scrollTo(0, 0);
          return;
        }

        if (response.ok && pageMain) {
          preparePageMain(pageMain);
          appMain.innerHTML = pageMain.innerHTML;
          appMain.setAttribute("aria-busy", "false");
          bindLoginForms(appMain);
          bindLoginRoleTabs(appMain);
        } else {
          throw new Error("Воридшавӣ иҷро нашуд. Лутфан аз нав кӯшиш кунед.");
        }
      } catch (error) {
        const existingError = appMain.querySelector(".form-error");
        if (existingError) {
          existingError.textContent = error.message;
        } else {
          const errorBox = document.createElement("div");
          errorBox.className = "form-error";
          errorBox.setAttribute("role", "alert");
          errorBox.textContent = error.message;
          form.prepend(errorBox);
        }
      } finally {
        if (submitButton) submitButton.disabled = false;
      }
    });
  });
}

bindLoginForms();

if (appMain && homeMarkup !== undefined) {
  document.addEventListener("click", (event) => {
    if (
      event.defaultPrevented ||
      event.button !== 0 ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey
    ) return;
    const link = event.target.closest("a[href]");
    if (!link || link.target || link.hasAttribute("download")) return;
    const target = new URL(link.href, window.location.origin);
    if (target.origin !== window.location.origin) return;
    closeMenus();
    if (target.pathname === window.location.pathname && target.search === window.location.search) return;
    event.preventDefault();
    navigateTo(target.href, true);
  });
  window.addEventListener("popstate", () => navigateTo(window.location.href, false));

  if (window.location.pathname === "/") {
    loadHomeNews();
  } else {
    navigateTo(window.location.href, false);
  }
}
