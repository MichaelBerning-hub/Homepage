// Cookielose Besucherstatistik mit PostHog (EU-Server).
// Keine Cookies, kein localStorage, keine Nutzerprofile, keine Sitzungsaufzeichnung.
// Zusätzlich gezählt: Klicks auf E-Mail-Links und PDF-Downloads sowie erfolgreich
// gesendete Anfragen (ohne Formularinhalte).
// Erklärt in der Datenschutzerklärung, Abschnitt 3.
(function () {
  if (!window.posthog || !/(^|\.)(michaelberning|berningai)\.com$/.test(location.hostname)) return;
  window.posthog.init('phc_s5rHCihHVMuikhYDrrvrWkr4ShthT3nAAireUYGGaFn5', {
    api_host: 'https://eu.i.posthog.com',
    defaults: '2026-08-30',
    cookieless_mode: 'always',
    person_profiles: 'identified_only',
    respect_dnt: true,
    autocapture: false,
    capture_dead_clicks: false,
    capture_heatmaps: false,
    capture_exceptions: false,
    capture_performance: false,
    disable_session_recording: true,
    disable_surveys: true,
    advanced_disable_flags: true,
    disable_external_dependency_loading: true
  });

  // Klicks auf E-Mail-Links und PDFs zählen. Erfasst wird nur, welcher Link geklickt
  // wurde (bei PDFs der Dateipfad, bei E-Mail-Links der Betreff), nie Eingaben.
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (/^mailto:/i.test(href)) {
      var m = /[?&]subject=([^&]*)/i.exec(href);
      window.posthog.capture('email_link_klick', {
        betreff: m ? decodeURIComponent(m[1]) : '',
        linktext: (a.textContent || '').trim().slice(0, 80)
      });
    } else {
      var u;
      try { u = new URL(href, location.href); } catch (err) { return; }
      if (/\.pdf$/i.test(u.pathname)) {
        window.posthog.capture('pdf_download', { datei: u.pathname });
      }
    }
  }, true);

  // Erfolgreich gesendete Anfrage (der Server leitet danach auf ?anfrage=ok weiter).
  if (/[?&]anfrage=ok\b/.test(location.search)) {
    window.posthog.capture('anfrage_gesendet', { formular: location.pathname.indexOf('/kontakt') === 0 ? 'erstgespraech' : 'firmenpilot' });
  }
})();
