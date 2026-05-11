(() => {
  const header = document.querySelector(".site-header");
  const nav = document.querySelector("#site-nav");
  const toggle = document.querySelector(".nav-toggle");
  const anchorLinks = Array.from(document.querySelectorAll('a[data-nav="anchor"]'));
  const sections = ["about", "news"]
    .map((id) => document.getElementById(id))
    .filter(Boolean);

  const getHeaderOffset = () => (header ? header.getBoundingClientRect().height : 0);

  const closeMenu = () => {
    if (!nav || !toggle) return;
    nav.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
  };

  const openMenu = () => {
    if (!nav || !toggle) return;
    nav.classList.add("is-open");
    toggle.setAttribute("aria-expanded", "true");
  };

  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const isOpen = nav.classList.contains("is-open");
      if (isOpen) closeMenu();
      else openMenu();
    });

    document.addEventListener("click", (e) => {
      const target = e.target;
      if (!(target instanceof HTMLElement)) return;
      const clickedInside = nav.contains(target) || toggle.contains(target);
      if (!clickedInside) closeMenu();
    });

    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeMenu();
    });
  }

  const scrollToHash = (hash) => {
    if (!hash || !hash.startsWith("#")) return false;
    const el = document.querySelector(hash);
    if (!el) return false;
    const offset = getHeaderOffset();
    const top = window.scrollY + el.getBoundingClientRect().top - offset - 10;
    window.scrollTo({ top, behavior: "smooth" });
    return true;
  };

  anchorLinks.forEach((a) => {
    a.addEventListener("click", (e) => {
      const href = a.getAttribute("href") || "";
      if (href.startsWith("#")) {
        e.preventDefault();
        closeMenu();
        scrollToHash(href);
        history.replaceState(null, "", href);
      }
    });
  });

  const setActiveLink = () => {
    const offset = getHeaderOffset() + 30;
    const y = window.scrollY + offset;
    let activeId = "";

    for (const s of sections) {
      const top = s.offsetTop;
      const bottom = top + s.offsetHeight;
      if (y >= top && y < bottom) {
        activeId = s.id;
        break;
      }
    }

    const set = (link) => link.classList.toggle("is-active", (link.getAttribute("href") || "") === `#${activeId}`);
    document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("is-active"));
    if (activeId) document.querySelectorAll(`.nav-link[href="#${activeId}"]`).forEach(set);
  };

  let ticking = false;
  window.addEventListener(
    "scroll",
    () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(() => {
        setActiveLink();
        ticking = false;
      });
    },
    { passive: true }
  );
  window.addEventListener("resize", setActiveLink, { passive: true });
  setActiveLink();

  if (location.hash) {
    setTimeout(() => {
      scrollToHash(location.hash);
    }, 0);
  }
})();

