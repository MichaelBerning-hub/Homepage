// Cookielose Besucherstatistik mit PostHog (EU-Server).
// Keine Cookies, kein localStorage, keine Nutzerprofile, keine Sitzungsaufzeichnung.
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
})();
