// Home: the light cycles once and settles on green. Documents: the section
// index lights passed sections green and the current one amber.
(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hero = document.querySelector('.signal.hero');
  if (hero) hero.classList.add(reduced ? 'static' : 'cycle');

  const links = [...document.querySelectorAll('.rail li a')];
  if (!links.length) return;
  const sections = links.map((a) => document.getElementById(decodeURIComponent(a.hash.slice(1))));
  const narrow = matchMedia('(max-width: 860px)');
  const details = document.querySelector('.rail details');
  if (narrow.matches && details) details.open = false;

  let frame = 0;
  const update = () => {
    frame = 0;
    const line = innerHeight * 0.3;
    let current = 0;
    sections.forEach((section, i) => { if (section && section.getBoundingClientRect().top <= line) current = i; });
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) current = sections.length - 1;
    links.forEach((a, i) => {
      const li = a.parentElement;
      li.classList.toggle('done', i < current);
      li.classList.toggle('now', i === current);
      if (i === current) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    });
  };
  addEventListener('scroll', () => { if (!frame) frame = requestAnimationFrame(update); }, { passive: true });
  addEventListener('resize', update);
  update();
})();
