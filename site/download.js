/* Сторінка завантаження: вкладки за пристроєм і посилання на магазини.
   Коли гра з'явиться в магазині, встав посилання сюди: кнопка ввімкнеться сама. */
const STORES = {
  play: '',   // https://play.google.com/store/apps/details?id=com.jonslab.cryp
  apple: ''   // https://apps.apple.com/app/id…
};
{
  for (const [name, url] of Object.entries(STORES)) {
    if (!url) continue;
    const button = document.querySelector(`[data-store=${name}]`);
    button.href = url; button.hidden = false;
    document.querySelector(`[data-soon=${name}]`).textContent = name === 'apple' ? 'Встанови з App Store або додай гру на початковий екран.' : 'Встанови з Google Play або файлом APK.';
    if (name === 'play') document.querySelector('[data-tab=apk]').classList.add('line'); // головною стає кнопка магазину
  }
  const tabs = [...document.querySelectorAll('[role=tab]')], ua = navigator.userAgent;
  const show = tab => tabs.forEach(t => {
    const on = t === tab, pane = document.getElementById(t.getAttribute('aria-controls'));
    t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
    pane.hidden = !on; pane.setAttribute('role', 'tabpanel'); pane.setAttribute('aria-labelledby', t.id);
  });
  tabs.forEach((tab, i) => {
    tab.onclick = () => show(tab);
    tab.onkeydown = e => { const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (step) { const next = tabs.at((i + step) % tabs.length); show(next); next.focus(); } };
  });
  document.querySelector('[data-tab=apk]').onclick = e => { e.preventDefault(); show(document.getElementById('tab-apk')); document.getElementById('tabs').scrollIntoView({ block: 'nearest' }); };
  // iPad видає себе за Mac, але має сенсорний екран. На Android, поки гри немає в Google Play, одразу відкривається APK.
  const android = STORES.play ? 'android' : 'apk';
  const device = /android/i.test(ua) ? android : /iphone|ipad|ipod/i.test(ua) || (/macintosh/i.test(ua) && navigator.maxTouchPoints > 1) ? 'ios' : 'pc';
  show(document.getElementById('tab-' + location.hash.slice(1)) || document.getElementById('tab-' + device));
  document.getElementById('tabs').hidden = false;
}
