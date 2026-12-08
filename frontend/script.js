// Keep navigation, forms, images and API requests on the Netlify origin.
// Netlify redirects proxy them to the backend without exposing Render URLs.
const BACKEND_URL = "";

if (BACKEND_URL) {
  document.querySelectorAll('a[href^="/"], form[action^="/"], img[src^="/"]').forEach((element) => {
    const attribute = element.tagName === "FORM" ? "action" : element.tagName === "IMG" ? "src" : "href";
    const value = element.getAttribute(attribute);
    if (value?.startsWith("/") && !value.startsWith("//")) {
      element.setAttribute(attribute, `${BACKEND_URL}${value}`);
    }
  });
}

window.apiGet = async function apiGet(path) {
  const response = await fetch(`${BACKEND_URL}${path}`, {
    credentials: "include",
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new Error(`Backend request failed: ${response.status}`);
  }
  return response.json();
};

window.apiSubmit = async function apiSubmit(path, formData) {
  const response = await fetch(`${BACKEND_URL}${path}`, {
    method: "POST",
    body: formData,
    credentials: "include",
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Backend request failed: ${response.status}`);
  }
  return response.redirected ? null : response.json().catch(() => null);
};

const translations = {
  tg: {
    university: "Донишгоҳи байналмилалии сайёҳӣ ва соҳибкории Тоҷикистон", home: "Асосӣ",
    leadership: "Роҳбарият", specialties: "Ихтисосҳо", schedule: "Ҷадвали дарсҳо",
    news: "Хабарҳо", announcements: "Эълонҳо", login: "Воридшавӣ",
    footer_note: "Омӯзиш. Рушд. Имкониятҳои нав.", contact: "Тамос",
    contact_details: "Маълумоти тамос", rights: "Ҳамаи ҳуқуқҳо ҳифз шудаанд",
    hero_tag: "Донишгоҳи байналмилалии сайёҳӣ ва соҳибкории Тоҷикистон",
    hero_title: "Дониш имрӯз.<br><em>Имконият фардо.</em>",
    hero_text: "Факултети соҳибкорӣ ва менеҷменти байналмилалӣ — макони дониш, ташаббус ва рушди пешвоёни оянда.",
    explore_specialties: "Ихтисосҳоро бинед", meet_team: "Бо роҳбарият шинос шавед",
    departments: "Кафедра", study_programs: "Ихтисос", opportunities: "Имконият",
    discover: "КАШФ КУНЕД", choose_path: "Роҳи худро интихоб кунед",
    discover_text: "Ҳамаи маълумоти муҳим барои донишҷӯён ва довталабон — дар як ҷо.",
    leadership_text: "Бо дастаи роҳбарии факултет шинос шавед.",
    specialties_text: "Самти таҳсил ва шавқи худро пайдо кунед.",
    schedule_text: "Ҷадвали ҳафтаи тоқ ва ҷуфтро бинед.",
    announcements_text: "Огоҳӣ ва хабарҳои муҳимро пайгирӣ кунед.",
    latest_news: "НАВИГАРИҲО", all_news: "Ҳамаи хабарҳо", read_more: "Муфассал →",
    no_news: "Ҳоло хабар нашр нашудааст.", important: "МУҲИМ",
    stay_updated: "Аз эълонҳо бохабар бошед",
    stay_updated_text: "Маълумоти тоза дар бораи ҳаёти донишҷӯӣ ва чорабиниҳо.",
    view_announcements: "Дидани эълонҳо"
  },
  ru: {
    university: "Международный университет туризма и предпринимательства Таджикистана",
    home: "Главная", leadership: "Руководство", specialties: "Специальности",
    schedule: "Расписание", news: "Новости", announcements: "Объявления", login: "Войти",
    footer_note: "Образование. Развитие. Новые возможности.", contact: "Контакты",
    contact_details: "Контактная информация", rights: "Все права защищены",
    hero_tag: "Международный университет туризма и предпринимательства Таджикистана",
    hero_title: "Знания сегодня.<br><em>Возможности завтра.</em>",
    hero_text: "Факультет предпринимательства и международного менеджмента — пространство знаний, инициативы и развития будущих лидеров.",
    explore_specialties: "Специальности", meet_team: "Познакомиться с руководством",
    departments: "Кафедры", study_programs: "Специальности", opportunities: "Возможности",
    discover: "ОТКРОЙТЕ", choose_path: "Выберите свой путь",
    discover_text: "Вся важная информация для студентов и абитуриентов — в одном месте.",
    leadership_text: "Познакомьтесь с руководством факультета.",
    specialties_text: "Найдите направление обучения по интересам.",
    schedule_text: "Смотрите расписание четной и нечетной недели.",
    announcements_text: "Следите за важными объявлениями.",
    latest_news: "НОВОСТИ", all_news: "Все новости", read_more: "Подробнее →",
    no_news: "Новостей пока нет.", important: "ВАЖНО",
    stay_updated: "Будьте в курсе объявлений",
    stay_updated_text: "Актуальная информация о студенческой жизни и мероприятиях.",
    view_announcements: "Смотреть объявления"
  },
  en: {
    university: "International University of Tourism and Entrepreneurship of Tajikistan",
    home: "Home", leadership: "Leadership", specialties: "Specialties",
    schedule: "Class schedule", news: "News", announcements: "Announcements", login: "Admin sign in",
    footer_note: "Learn. Grow. Find new opportunities.", contact: "Contact",
    contact_details: "Contact details", rights: "All rights reserved",
    hero_tag: "International University of Tourism and Entrepreneurship of Tajikistan",
    hero_title: "Knowledge today.<br><em>Opportunity tomorrow.</em>",
    hero_text: "The Faculty of Entrepreneurship and International Management is a place for knowledge, initiative, and tomorrow's leaders.",
    explore_specialties: "Explore specialties", meet_team: "Meet our leadership",
    departments: "Departments", study_programs: "Programs", opportunities: "Opportunities",
    discover: "DISCOVER", choose_path: "Choose your path",
    discover_text: "Essential information for students and applicants — all in one place.",
    leadership_text: "Meet the faculty leadership team.",
    specialties_text: "Find a study path that matches your interests.",
    schedule_text: "View odd and even week schedules.",
    announcements_text: "Keep up with important notices.",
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
