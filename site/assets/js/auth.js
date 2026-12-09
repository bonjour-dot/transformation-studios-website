// Branded sign-in pages: /login/, /auth/callback/, /account/, /reset-password/ (AUTH-BRAND-001).
//
// They talk to the same Supabase project as the apps, with the same public ("anon") key the apps ship with.
// No library, no cookies: the web session lives in sessionStorage (this tab only) and is gone when the tab closes.
// The apps never need these pages: they sign in by themselves and keep their own return links.
//
// Security rules kept here:
// - Google and Apple use PKCE: the secret (verifier) never leaves this tab; a code that arrives without it is not sent.
// - Tokens and one-time links are removed from the address bar before anything else runs.
// - A one-time email link is only used when the person presses the button (mail scanners that open links can't use it up).
// - The only places these pages send people are fixed paths on this site (no open redirects).
(function () {
  "use strict";

  var CFG = {
    supabase: "https://wfpunqgvlvxyrbpyxnwv.supabase.co",
    // Public anon key (the same one inside the apps). It only allows what the database's security rules allow.
    anonKey: "sb_publishable_zYbgWUNmq-ld7C-GqI7-Cg_t3SastiK",
    origin: "https://transformationstudio.site",
    callback: "/auth/callback/",
    reset: "/reset-password/",
    minPassword: 12
  };
  var ORIGIN = location.origin === CFG.origin ? CFG.origin : location.origin; // local preview uses its own address
  var STORE = "ts-web-session", VERIFIER = "ts-pkce-verifier", LANG = "ts-lang";

  // ------------------------------------------------------------------ words
  var T = {
    en: {
      langName: "English",
      appNote: "Using the app? You don't need this page: the app signs you in by itself.",
      loginEyebrow: "Account", loginTitle: "Sign in", loginLead: "See your plan and your AI credits, and manage your account.",
      apple: "Continue with Apple", google: "Continue with Google", or: "or",
      email: "Email", password: "Password", signIn: "Sign in", forgot: "Forgot your password?",
      noAccount: "No account yet? Create one in the app: it takes a few seconds.",
      working: "One moment…",
      cbEyebrow: "Sign-in", cbWorking: "Finishing signing in…",
      cbNothingTitle: "Nothing to finish here", cbNothingLead: "This page finishes sign-ins and email links. Open it from the link you received, or sign in again.",
      confirmTitle: "Confirm your email", confirmLead: "Press the button to confirm your email address.", confirmBtn: "Confirm my email",
      confirmedTitle: "Your email is confirmed", confirmedLead: "Go back to Transformation Studio and sign in with your email and password.",
      emailChangedTitle: "Your new email is confirmed", emailChangedLead: "Use your new email address the next time you sign in.",
      otherDeviceTitle: "This sign-in started somewhere else", otherDeviceLead: "Open the app or the page where you started, and try again from there.",
      failTitle: "Sign-in didn't finish", backToSignIn: "Back to sign in", openSupport: "Get support",
      resetEyebrow: "Password", resetTitle: "Choose a new password", resetLead: "Enter a new password for your account.",
      newPassword: "New password", repeatPassword: "Repeat the new password", savePassword: "Save the new password",
      signOutOthers: "Also sign out on my other devices",
      resetDoneTitle: "Your password is changed", resetDoneLead: "Open Transformation Studio and sign in with your new password.",
      requestTitle: "Reset your password", requestLead: "Enter the email you sign in with. We'll send you a link to choose a new password.",
      sendLink: "Send the link", requestSent: "If an account uses this email, a link is on its way. It works once and expires after one hour.",
      appleGoogleHint: "Signed in with Apple or Google? You have no password here: use the same button again.",
      accEyebrow: "Account", accTitle: "Your account", signedInAs: "Signed in as", methods: "Sign-in methods",
      plan: "Plan", noPlan: "No subscription", planUntil: "Renews or ends on {date}", aiCredits: "AI credits this month",
      aiLeft: "{left} of {total} left", aiResets: "Resets on {date}", planUnavailable: "Your plan couldn't be loaded. Try again in a moment.",
      manageSub: "Manage subscription", manageSubHint: "Subscriptions are managed by Apple, with the Apple ID you subscribed with.",
      deleteTitle: "Delete your account", deleteLead: "Delete it from the app (Account › Delete My Account) or write to us. It's done within 30 days.",
      signOut: "Sign out", signedOut: "You're signed out.",
      privacy: "Privacy", terms: "Terms", support: "Support",
      e_invalid_credentials: "That email and password don't match an account.",
      e_email_not_confirmed: "Confirm your email first: open the link we sent you.",
      e_rate: "Too many tries. Wait a few minutes and try again.",
      e_weak_password: "Choose a longer password: at least {n} characters, not easy to guess.",
      e_same_password: "That's your current password. Choose a new one.",
      e_mismatch: "The two passwords aren't the same.",
      e_expired: "This link has expired or was already used. Ask for a new one.",
      e_denied: "Sign-in was cancelled.",
      e_banned: "This account can't sign in. Contact support.",
      e_network: "No connection to the server. Check your internet and try again.",
      e_session: "Your session has ended. Sign in again.",
      e_generic: "Something went wrong. Try again.",
      e_email: "Enter a valid email address."
    },
    fr: {
      langName: "Français",
      appNote: "Vous utilisez l'app ? Cette page n'est pas nécessaire : l'app vous connecte toute seule.",
      loginEyebrow: "Compte", loginTitle: "Se connecter", loginLead: "Consultez votre abonnement et vos crédits IA, et gérez votre compte.",
      apple: "Continuer avec Apple", google: "Continuer avec Google", or: "ou",
      email: "E-mail", password: "Mot de passe", signIn: "Se connecter", forgot: "Mot de passe oublié ?",
      noAccount: "Pas encore de compte ? Créez-le dans l'app : c'est l'affaire de quelques secondes.",
      working: "Un instant…",
      cbEyebrow: "Connexion", cbWorking: "Connexion en cours…",
      cbNothingTitle: "Rien à terminer ici", cbNothingLead: "Cette page termine les connexions et les liens reçus par e-mail. Ouvrez-la depuis le lien reçu, ou reconnectez-vous.",
      confirmTitle: "Confirmez votre e-mail", confirmLead: "Appuyez sur le bouton pour confirmer votre adresse e-mail.", confirmBtn: "Confirmer mon e-mail",
      confirmedTitle: "Votre e-mail est confirmé", confirmedLead: "Revenez dans Transformation Studio et connectez-vous avec votre e-mail et votre mot de passe.",
      emailChangedTitle: "Votre nouvel e-mail est confirmé", emailChangedLead: "Utilisez votre nouvelle adresse à votre prochaine connexion.",
      otherDeviceTitle: "Cette connexion a commencé ailleurs", otherDeviceLead: "Ouvrez l'app ou la page où vous l'avez commencée, et réessayez depuis là.",
      failTitle: "La connexion n'a pas abouti", backToSignIn: "Retour à la connexion", openSupport: "Obtenir de l'aide",
      resetEyebrow: "Mot de passe", resetTitle: "Choisissez un nouveau mot de passe", resetLead: "Saisissez un nouveau mot de passe pour votre compte.",
      newPassword: "Nouveau mot de passe", repeatPassword: "Répétez le nouveau mot de passe", savePassword: "Enregistrer le mot de passe",
      signOutOthers: "Me déconnecter aussi sur mes autres appareils",
      resetDoneTitle: "Votre mot de passe est modifié", resetDoneLead: "Ouvrez Transformation Studio et connectez-vous avec votre nouveau mot de passe.",
      requestTitle: "Réinitialiser votre mot de passe", requestLead: "Saisissez l'e-mail avec lequel vous vous connectez. Nous vous enverrons un lien pour choisir un nouveau mot de passe.",
      sendLink: "Envoyer le lien", requestSent: "Si un compte utilise cet e-mail, un lien est en route. Il ne fonctionne qu'une fois et expire au bout d'une heure.",
      appleGoogleHint: "Connecté avec Apple ou Google ? Vous n'avez pas de mot de passe ici : utilisez à nouveau le même bouton.",
      accEyebrow: "Compte", accTitle: "Votre compte", signedInAs: "Connecté en tant que", methods: "Moyens de connexion",
      plan: "Abonnement", noPlan: "Pas d'abonnement", planUntil: "Renouvellement ou fin le {date}", aiCredits: "Crédits IA ce mois-ci",
      aiLeft: "{left} sur {total} restants", aiResets: "Remis à zéro le {date}", planUnavailable: "Impossible de charger votre abonnement. Réessayez dans un instant.",
      manageSub: "Gérer l'abonnement", manageSubHint: "Les abonnements sont gérés par Apple, avec l'identifiant Apple utilisé pour vous abonner.",
      deleteTitle: "Supprimer votre compte", deleteLead: "Supprimez-le depuis l'app (Compte › Supprimer mon compte) ou écrivez-nous. C'est fait sous 30 jours.",
      signOut: "Se déconnecter", signedOut: "Vous êtes déconnecté.",
      privacy: "Confidentialité", terms: "Conditions", support: "Assistance",
      e_invalid_credentials: "Cet e-mail et ce mot de passe ne correspondent à aucun compte.",
      e_email_not_confirmed: "Confirmez d'abord votre e-mail : ouvrez le lien que nous vous avons envoyé.",
      e_rate: "Trop d'essais. Patientez quelques minutes puis réessayez.",
      e_weak_password: "Choisissez un mot de passe plus long : au moins {n} caractères, difficile à deviner.",
      e_same_password: "C'est votre mot de passe actuel. Choisissez-en un nouveau.",
      e_mismatch: "Les deux mots de passe ne sont pas identiques.",
      e_expired: "Ce lien a expiré ou a déjà servi. Demandez-en un nouveau.",
      e_denied: "La connexion a été annulée.",
      e_banned: "Ce compte ne peut pas se connecter. Contactez l'assistance.",
      e_network: "Pas de connexion au serveur. Vérifiez votre connexion Internet et réessayez.",
      e_session: "Votre session est terminée. Reconnectez-vous.",
      e_generic: "Un problème est survenu. Réessayez.",
      e_email: "Saisissez une adresse e-mail valide."
    },
    es: {
      langName: "Español",
      appNote: "¿Usas la app? No necesitas esta página: la app inicia sesión por sí sola.",
      loginEyebrow: "Cuenta", loginTitle: "Iniciar sesión", loginLead: "Consulta tu plan y tus créditos de IA, y administra tu cuenta.",
      apple: "Continuar con Apple", google: "Continuar con Google", or: "o",
      email: "Correo electrónico", password: "Contraseña", signIn: "Iniciar sesión", forgot: "¿Olvidaste tu contraseña?",
      noAccount: "¿Aún no tienes cuenta? Créala en la app: toma unos segundos.",
      working: "Un momento…",
      cbEyebrow: "Inicio de sesión", cbWorking: "Terminando de iniciar sesión…",
      cbNothingTitle: "No hay nada que terminar aquí", cbNothingLead: "Esta página termina los inicios de sesión y los enlaces por correo. Ábrela desde el enlace que recibiste o vuelve a iniciar sesión.",
      confirmTitle: "Confirma tu correo", confirmLead: "Presiona el botón para confirmar tu dirección de correo.", confirmBtn: "Confirmar mi correo",
      confirmedTitle: "Tu correo está confirmado", confirmedLead: "Vuelve a Transformation Studio e inicia sesión con tu correo y tu contraseña.",
      emailChangedTitle: "Tu nuevo correo está confirmado", emailChangedLead: "Usa tu nueva dirección la próxima vez que inicies sesión.",
      otherDeviceTitle: "Este inicio de sesión empezó en otro lugar", otherDeviceLead: "Abre la app o la página donde lo empezaste y vuelve a intentarlo desde ahí.",
      failTitle: "No se completó el inicio de sesión", backToSignIn: "Volver a iniciar sesión", openSupport: "Obtener ayuda",
      resetEyebrow: "Contraseña", resetTitle: "Elige una nueva contraseña", resetLead: "Escribe una nueva contraseña para tu cuenta.",
      newPassword: "Nueva contraseña", repeatPassword: "Repite la nueva contraseña", savePassword: "Guardar la nueva contraseña",
      signOutOthers: "Cerrar sesión también en mis otros dispositivos",
      resetDoneTitle: "Tu contraseña se cambió", resetDoneLead: "Abre Transformation Studio e inicia sesión con tu nueva contraseña.",
      requestTitle: "Restablece tu contraseña", requestLead: "Escribe el correo con el que inicias sesión. Te enviaremos un enlace para elegir una nueva contraseña.",
      sendLink: "Enviar el enlace", requestSent: "Si una cuenta usa este correo, el enlace va en camino. Funciona una sola vez y vence en una hora.",
      appleGoogleHint: "¿Iniciaste sesión con Apple o Google? No tienes contraseña aquí: usa el mismo botón otra vez.",
      accEyebrow: "Cuenta", accTitle: "Tu cuenta", signedInAs: "Sesión iniciada como", methods: "Formas de iniciar sesión",
      plan: "Plan", noPlan: "Sin suscripción", planUntil: "Se renueva o termina el {date}", aiCredits: "Créditos de IA este mes",
      aiLeft: "Quedan {left} de {total}", aiResets: "Se reinician el {date}", planUnavailable: "No se pudo cargar tu plan. Inténtalo de nuevo en un momento.",
      manageSub: "Administrar suscripción", manageSubHint: "Apple administra las suscripciones, con el Apple ID con el que te suscribiste.",
      deleteTitle: "Eliminar tu cuenta", deleteLead: "Elimínala desde la app (Cuenta › Eliminar mi cuenta) o escríbenos. Se hace en un plazo de 30 días.",
      signOut: "Cerrar sesión", signedOut: "Cerraste sesión.",
      privacy: "Privacidad", terms: "Términos", support: "Soporte",
      e_invalid_credentials: "Ese correo y esa contraseña no coinciden con ninguna cuenta.",
      e_email_not_confirmed: "Primero confirma tu correo: abre el enlace que te enviamos.",
      e_rate: "Demasiados intentos. Espera unos minutos y vuelve a intentarlo.",
      e_weak_password: "Elige una contraseña más larga: al menos {n} caracteres y difícil de adivinar.",
      e_same_password: "Esa es tu contraseña actual. Elige una nueva.",
      e_mismatch: "Las dos contraseñas no son iguales.",
      e_expired: "Este enlace venció o ya se usó. Pide uno nuevo.",
      e_denied: "Se canceló el inicio de sesión.",
      e_banned: "Esta cuenta no puede iniciar sesión. Contacta a soporte.",
      e_network: "No hay conexión con el servidor. Revisa tu internet y vuelve a intentarlo.",
      e_session: "Tu sesión terminó. Vuelve a iniciar sesión.",
      e_generic: "Algo salió mal. Inténtalo de nuevo.",
      e_email: "Escribe un correo electrónico válido."
    },
    de: {
      langName: "Deutsch",
      appNote: "Du nutzt die App? Dann brauchst du diese Seite nicht: Die App meldet dich selbst an.",
      loginEyebrow: "Konto", loginTitle: "Anmelden", loginLead: "Sieh dir dein Abo und deine KI-Guthaben an und verwalte dein Konto.",
      apple: "Mit Apple fortfahren", google: "Mit Google fortfahren", or: "oder",
      email: "E-Mail", password: "Passwort", signIn: "Anmelden", forgot: "Passwort vergessen?",
      noAccount: "Noch kein Konto? Erstelle es in der App: Das dauert nur ein paar Sekunden.",
      working: "Einen Moment …",
      cbEyebrow: "Anmeldung", cbWorking: "Anmeldung wird abgeschlossen …",
      cbNothingTitle: "Hier gibt es nichts abzuschließen", cbNothingLead: "Diese Seite schließt Anmeldungen und E-Mail-Links ab. Öffne sie über den Link, den du bekommen hast, oder melde dich erneut an.",
      confirmTitle: "Bestätige deine E-Mail", confirmLead: "Tippe auf die Schaltfläche, um deine E-Mail-Adresse zu bestätigen.", confirmBtn: "E-Mail bestätigen",
      confirmedTitle: "Deine E-Mail ist bestätigt", confirmedLead: "Geh zurück zu Transformation Studio und melde dich mit E-Mail und Passwort an.",
      emailChangedTitle: "Deine neue E-Mail ist bestätigt", emailChangedLead: "Verwende deine neue Adresse bei der nächsten Anmeldung.",
      otherDeviceTitle: "Diese Anmeldung wurde woanders gestartet", otherDeviceLead: "Öffne die App oder die Seite, auf der du begonnen hast, und versuche es dort noch einmal.",
      failTitle: "Die Anmeldung wurde nicht abgeschlossen", backToSignIn: "Zurück zur Anmeldung", openSupport: "Hilfe erhalten",
      resetEyebrow: "Passwort", resetTitle: "Wähle ein neues Passwort", resetLead: "Gib ein neues Passwort für dein Konto ein.",
      newPassword: "Neues Passwort", repeatPassword: "Neues Passwort wiederholen", savePassword: "Neues Passwort speichern",
      signOutOthers: "Auch auf meinen anderen Geräten abmelden",
      resetDoneTitle: "Dein Passwort wurde geändert", resetDoneLead: "Öffne Transformation Studio und melde dich mit deinem neuen Passwort an.",
      requestTitle: "Passwort zurücksetzen", requestLead: "Gib die E-Mail-Adresse ein, mit der du dich anmeldest. Wir schicken dir einen Link, um ein neues Passwort zu wählen.",
      sendLink: "Link senden", requestSent: "Wenn ein Konto diese E-Mail-Adresse nutzt, ist ein Link unterwegs. Er funktioniert einmal und läuft nach einer Stunde ab.",
      appleGoogleHint: "Mit Apple oder Google angemeldet? Dann hast du hier kein Passwort: Nutze einfach wieder dieselbe Schaltfläche.",
      accEyebrow: "Konto", accTitle: "Dein Konto", signedInAs: "Angemeldet als", methods: "Anmeldemethoden",
      plan: "Abo", noPlan: "Kein Abo", planUntil: "Verlängert sich oder endet am {date}", aiCredits: "KI-Guthaben diesen Monat",
      aiLeft: "{left} von {total} übrig", aiResets: "Wird am {date} zurückgesetzt", planUnavailable: "Dein Abo konnte nicht geladen werden. Versuche es gleich noch einmal.",
      manageSub: "Abo verwalten", manageSubHint: "Abos werden von Apple verwaltet, mit der Apple-ID, mit der du abonniert hast.",
      deleteTitle: "Konto löschen", deleteLead: "Lösche es in der App (Konto › Mein Konto löschen) oder schreib uns. Es wird innerhalb von 30 Tagen erledigt.",
      signOut: "Abmelden", signedOut: "Du bist abgemeldet.",
      privacy: "Datenschutz", terms: "Bedingungen", support: "Support",
      e_invalid_credentials: "Diese E-Mail und dieses Passwort passen zu keinem Konto.",
      e_email_not_confirmed: "Bestätige zuerst deine E-Mail: Öffne den Link, den wir dir geschickt haben.",
      e_rate: "Zu viele Versuche. Warte ein paar Minuten und versuche es erneut.",
      e_weak_password: "Wähle ein längeres Passwort: mindestens {n} Zeichen und schwer zu erraten.",
      e_same_password: "Das ist dein aktuelles Passwort. Wähle ein neues.",
      e_mismatch: "Die beiden Passwörter stimmen nicht überein.",
      e_expired: "Dieser Link ist abgelaufen oder wurde schon benutzt. Fordere einen neuen an.",
      e_denied: "Die Anmeldung wurde abgebrochen.",
      e_banned: "Mit diesem Konto ist keine Anmeldung möglich. Wende dich an den Support.",
      e_network: "Keine Verbindung zum Server. Prüfe deine Internetverbindung und versuche es erneut.",
      e_session: "Deine Sitzung ist abgelaufen. Melde dich erneut an.",
      e_generic: "Etwas ist schiefgelaufen. Versuche es erneut.",
      e_email: "Gib eine gültige E-Mail-Adresse ein."
    }
  };
  var LANGS = ["en", "fr", "es", "de"];
  function pickLang() {
    var q = new URLSearchParams(location.search).get("lang");
    var saved = null; try { saved = localStorage.getItem(LANG); } catch (e) {}
    var wanted = [q, saved].concat(navigator.languages || [navigator.language || "en"]);
    for (var i = 0; i < wanted.length; i++) { var l = (wanted[i] || "").slice(0, 2).toLowerCase(); if (LANGS.indexOf(l) >= 0) return l; }
    return "en";
  }
  var lang = pickLang();
  function t(key, vars) {
    var s = (T[lang] && T[lang][key]) || T.en[key] || key;
    if (vars) Object.keys(vars).forEach(function (k) { s = s.split("{" + k + "}").join(String(vars[k])); });
    return s;
  }
  function fmtDate(iso) {
    var d = new Date(iso); if (isNaN(d)) return "";
    return new Intl.DateTimeFormat(lang, { dateStyle: "long" }).format(d);
  }
  function fmtNum(n) { return new Intl.NumberFormat(lang, { maximumFractionDigits: 0 }).format(n); }

  // ------------------------------------------------------------------ small DOM helpers (text only, never HTML from outside)
  var root = document.getElementById("auth");
  if (!root) return;
  var view = root.getAttribute("data-view");
  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (attrs[k] === undefined || attrs[k] === null) return;
      if (k === "text") n.textContent = attrs[k];
      else if (k === "on") Object.keys(attrs.on).forEach(function (ev) { n.addEventListener(ev, attrs.on[ev]); });
      else n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }
  function screen(eyebrow, title, lead, body) {
    root.textContent = "";
    root.appendChild(el("div", { class: "eyebrow", text: eyebrow }));
    root.appendChild(el("h1", { text: title }));
    if (lead) root.appendChild(el("p", { class: "lead", text: lead }));
    var box = el("div", { class: "auth-body" }, body || []);
    root.appendChild(box);
    var h = root.querySelector("h1"); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    return box;
  }
  function status(kind) { return el("p", { class: "auth-status" + (kind ? " " + kind : ""), role: kind === "err" ? "alert" : "status", "aria-live": "polite" }); }
  function button(label, cls, onClick, type) { return el("button", { class: "btn " + (cls || "btn-primary"), type: type || "button", text: label, on: onClick ? { click: onClick } : undefined }); }
  function link(label, href, cls) { return el("a", { class: cls || "btn btn-ghost", href: href, text: label }); }
  function field(id, label, type, auto) {
    return el("label", { class: "auth-field", for: id }, [
      el("span", { text: label }),
      el("input", { id: id, name: id, type: type, autocomplete: auto, required: "required", spellcheck: "false", autocapitalize: "none" })
    ]);
  }
  function busy(form, on) { form.querySelectorAll("button,input").forEach(function (b) { b.disabled = on; }); form.setAttribute("aria-busy", on ? "true" : "false"); }
  function go(path) { location.replace(path); } // fixed paths on this site only

  // ------------------------------------------------------------------ Supabase Auth REST (the same endpoints the apps use)
  function api(path, opts) {
    opts = opts || {};
    var headers = { apikey: CFG.anonKey, "Content-Type": "application/json" };
    if (opts.bearer) headers.Authorization = "Bearer " + opts.bearer;
    return fetch(CFG.supabase + path, {
      method: opts.method || (opts.body ? "POST" : "GET"), headers: headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined, credentials: "omit", cache: "no-store", referrerPolicy: "no-referrer"
    }).then(function (r) {
      return r.text().then(function (txt) {
        var j = {}; try { j = txt ? JSON.parse(txt) : {}; } catch (e) {}
        if (!r.ok) { var err = new Error(j.msg || j.error_description || j.message || ("HTTP " + r.status)); err.status = r.status; err.code = j.error_code || j.code || j.error || ""; throw err; }
        return j;
      });
    }, function () { var e = new Error("network"); e.code = "network"; throw e; });
  }
  function errorText(e) {
    var c = String((e && e.code) || "").toLowerCase(), m = String((e && e.message) || "").toLowerCase();
    if (c === "network") return t("e_network");
    if (c === "invalid_credentials" || m.indexOf("invalid login") >= 0) return t("e_invalid_credentials");
    if (c === "email_not_confirmed") return t("e_email_not_confirmed");
    if (c.indexOf("rate_limit") >= 0 || e.status === 429) return t("e_rate");
    if (c === "weak_password") return t("e_weak_password", { n: CFG.minPassword });
    if (c === "same_password") return t("e_same_password");
    if (c === "otp_expired" || c === "flow_state_expired" || c === "flow_state_not_found" || c === "bad_code_verifier" || m.indexOf("expired") >= 0) return t("e_expired");
    if (c === "access_denied") return t("e_denied");
    if (c === "user_banned") return t("e_banned");
    if (c === "session_not_found" || c === "refresh_token_not_found" || c === "bad_jwt") return t("e_session");
    return t("e_generic");
  }

  // Session: this tab only.
  function saveSession(s) {
    var keep = { access_token: s.access_token, refresh_token: s.refresh_token, expires_at: s.expires_at || Math.floor(Date.now() / 1000) + (s.expires_in || 3600) };
    try { sessionStorage.setItem(STORE, JSON.stringify(keep)); } catch (e) {}
  }
  function loadSession() { try { return JSON.parse(sessionStorage.getItem(STORE) || "null"); } catch (e) { return null; } }
  function clearSession() { try { sessionStorage.removeItem(STORE); sessionStorage.removeItem(VERIFIER); } catch (e) {} }
  var refreshing = null;
  function freshSession() {
    var s = loadSession(); if (!s || !s.refresh_token) return Promise.resolve(null);
    if (s.expires_at - 60 > Date.now() / 1000) return Promise.resolve(s);
    if (!refreshing) refreshing = api("/auth/v1/token?grant_type=refresh_token", { body: { refresh_token: s.refresh_token } })
      .then(function (n) { saveSession(n); return loadSession(); }, function (e) {
        if (e.status === 400 || e.status === 401 || e.status === 403) { clearSession(); return null; } // only a refused token signs out
        throw e;
      }).then(function (v) { refreshing = null; return v; }, function (e) { refreshing = null; throw e; });
    return refreshing;
  }
  // A session made only to finish an email link is closed straight away, so no web session is left behind.
  function closeSession(token, scope) { return api("/auth/v1/logout?scope=" + (scope || "local"), { body: {}, bearer: token }).catch(function () {}); }

  // PKCE (RFC 7636, S256)
  function b64url(bytes) { var s = ""; bytes.forEach(function (b) { s += String.fromCharCode(b); }); return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
  function pkce() {
    var v = b64url(crypto.getRandomValues(new Uint8Array(32)));
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(v)).then(function (h) { return { verifier: v, challenge: b64url(new Uint8Array(h)) }; });
  }
  function startProvider(provider) {
    return pkce().then(function (p) {
      sessionStorage.setItem(VERIFIER, p.verifier);
      var q = new URLSearchParams({ provider: provider, redirect_to: ORIGIN + CFG.callback, code_challenge: p.challenge, code_challenge_method: "s256" });
      location.assign(CFG.supabase + "/auth/v1/authorize?" + q.toString());
    });
  }

  // Reads ?query and #fragment once, then removes them from the address bar (and from history) before anything else.
  function takeParams() {
    var out = {};
    new URLSearchParams(location.search).forEach(function (v, k) { out[k] = v; });
    new URLSearchParams(location.hash.replace(/^#/, "")).forEach(function (v, k) { out[k] = v; });
    if (location.search || location.hash) history.replaceState(null, "", location.pathname + (out.lang ? "?lang=" + encodeURIComponent(out.lang) : ""));
    return out;
  }
  var P = takeParams(), redraw = null;
  var EMAIL_TYPES = { email: 1, signup: 1, email_change: 1, invite: 1, magiclink: 1 };

  // ------------------------------------------------------------------ pages
  function footerLinks() {
    return el("p", { class: "auth-links" }, [
      el("a", { href: "/privacy/", text: t("privacy") }), el("a", { href: "/terms/", text: t("terms") }), el("a", { href: "/support/", text: t("support") })
    ]);
  }
  function failScreen(e) {
    redraw = function () { failScreen(e); };
    var message = errorText(e);
    screen(t("cbEyebrow"), t("failTitle"), null, [
      el("p", { class: "auth-status err", role: "alert", text: message }),
      el("p", { class: "cta-row" }, [link(t("backToSignIn"), "/login/", "btn btn-primary"), link(t("openSupport"), "/support/")]),
      footerLinks()
    ]);
  }

  function loginPage() {
    var p = P;
    freshSession().then(function (s) {
      if (s) return go("/account/");
      var st = status();
      var form = el("form", { class: "auth-form", novalidate: "novalidate" }, [
        field("email", t("email"), "email", "username"),
        field("password", t("password"), "password", "current-password"),
        button(t("signIn"), "btn-primary", null, "submit"), st
      ]);
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var email = form.email.value.trim(), pw = form.password.value;
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { st.className = "auth-status err"; st.textContent = t("e_email"); return; }
        busy(form, true); st.className = "auth-status"; st.textContent = t("working");
        api("/auth/v1/token?grant_type=password", { body: { email: email, password: pw } }).then(function (s) { saveSession(s); go("/account/"); },
          function (e) { busy(form, false); st.className = "auth-status err"; st.textContent = errorText(e); });
      });
      var providers = el("div", { class: "auth-providers" }, [
        button(t("apple"), "btn-provider btn-apple", function (e) { e.target.disabled = true; startProvider("apple").catch(function () { e.target.disabled = false; }); }),
        button(t("google"), "btn-provider btn-google", function (e) { e.target.disabled = true; startProvider("google").catch(function () { e.target.disabled = false; }); })
      ]);
      screen(t("loginEyebrow"), t("loginTitle"), t("loginLead"), [
        el("p", { class: "auth-note", text: t("appNote") }),
        p.error ? el("p", { class: "auth-status err", role: "alert", text: errorText({ code: p.error_code || p.error }) }) : null,
        providers,
        el("div", { class: "auth-or" }, [el("span", { text: t("or") })]),
        form,
        el("p", { class: "auth-small" }, [el("a", { href: CFG.reset, text: t("forgot") })]),
        el("p", { class: "auth-small muted", text: t("noAccount") }),
        footerLinks()
      ]);
    }, failScreen);
  }

  function callbackPage() {
    var p = P;
    screen(t("cbEyebrow"), t("cbWorking"), null, []);
    if (p.error || p.error_code) return failScreen({ code: p.error_code || p.error, message: p.error_description });
    // Google or Apple came back with a PKCE code.
    if (p.code) {
      var verifier = null; try { verifier = sessionStorage.getItem(VERIFIER); sessionStorage.removeItem(VERIFIER); } catch (e) {}
      if (!verifier) return otherDevice();
      redraw = function () { screen(t("cbEyebrow"), t("cbWorking"), null, []); };
      return api("/auth/v1/token?grant_type=pkce", { body: { auth_code: p.code, code_verifier: verifier } })
        .then(function (s) { saveSession(s); go("/account/"); }, failScreen);
    }
    // A password-reset link: the reset page does the rest.
    if (p.type === "recovery" && (p.token_hash || p.access_token)) {
      var frag = new URLSearchParams(); ["token_hash", "access_token", "type"].forEach(function (k) { if (p[k]) frag.set(k, p[k]); });
      return go(CFG.reset + "#" + frag.toString());
    }
    // An email-confirmation link (new template): confirm only when the person presses the button.
    if (p.token_hash && EMAIL_TYPES[p.type]) {
      var st = status();
      var btn = button(t("confirmBtn"), "btn-primary", function () {
        btn.disabled = true; st.className = "auth-status"; st.textContent = t("working");
        api("/auth/v1/verify", { body: { type: p.type === "signup" ? "email" : p.type, token_hash: p.token_hash } }).then(function (s) {
          return (s && s.access_token ? closeSession(s.access_token) : Promise.resolve()).then(function () { confirmed(p.type); });
        }, function (e) { btn.disabled = false; st.className = "auth-status err"; st.textContent = errorText(e); });
      });
      return screen(t("cbEyebrow"), t("confirmTitle"), t("confirmLead"), [btn, st, footerLinks()]);
    }
    // An email-confirmation link (old template) already verified by Supabase: close that web session, say it's done.
    if (p.access_token && EMAIL_TYPES[p.type]) return closeSession(p.access_token).then(function () { confirmed(p.type); });
    screen(t("cbEyebrow"), t("cbNothingTitle"), t("cbNothingLead"), [el("p", { class: "cta-row" }, [link(t("backToSignIn"), "/login/", "btn btn-primary"), link(t("openSupport"), "/support/")]), footerLinks()]);
  }
  function otherDevice() {
    redraw = otherDevice;
    screen(t("cbEyebrow"), t("otherDeviceTitle"), t("otherDeviceLead"), [el("p", { class: "cta-row" }, [link(t("backToSignIn"), "/login/", "btn btn-primary")])]);
  }
  function confirmed(type) {
    redraw = function () { confirmed(type); };
    var changed = type === "email_change";
    screen(t("cbEyebrow"), t(changed ? "emailChangedTitle" : "confirmedTitle"), t(changed ? "emailChangedLead" : "confirmedLead"), [footerLinks()]);
  }

  function resetPage() {
    var p = P;
    if (!(p.token_hash || p.access_token)) return requestReset();
    var st = status();
    var form = el("form", { class: "auth-form", novalidate: "novalidate" }, [
      field("pw1", t("newPassword"), "password", "new-password"),
      field("pw2", t("repeatPassword"), "password", "new-password"),
      el("label", { class: "auth-check" }, [el("input", { type: "checkbox", id: "others" }), el("span", { text: t("signOutOthers") })]),
      button(t("savePassword"), "btn-primary", null, "submit"), st
    ]);
    form.pw1.setAttribute("minlength", String(CFG.minPassword));
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var a = form.pw1.value, b = form.pw2.value;
      function fail(msg) { busy(form, false); st.className = "auth-status err"; st.textContent = msg; }
      if (a.length < CFG.minPassword) return fail(t("e_weak_password", { n: CFG.minPassword }));
      if (a !== b) return fail(t("e_mismatch"));
      busy(form, true); st.className = "auth-status"; st.textContent = t("working");
      // The one-time link is used only now, when the person presses Save.
      var session = p.token_hash ? api("/auth/v1/verify", { body: { type: "recovery", token_hash: p.token_hash } }).then(function (s) {
            // The link is now spent: keep its short session in memory so a retry (say, a too-weak password) still works.
            p.access_token = s.access_token; delete p.token_hash; return s.access_token;
          })
                                 : Promise.resolve(p.access_token);
      session.then(function (token) {
        return api("/auth/v1/user", { method: "PUT", bearer: token, body: { password: a } }).then(function () {
          return closeSession(token, form.others.checked ? "others" : "local").then(function () { return form.others.checked ? closeSession(token, "local") : null; });
        });
      }).then(function () {
        P = {}; resetDone();
      }, function (e) { fail(errorText(e)); });
    });
    screen(t("resetEyebrow"), t("resetTitle"), t("resetLead"), [form, footerLinks()]);
  }
  function resetDone() { redraw = resetDone; screen(t("resetEyebrow"), t("resetDoneTitle"), t("resetDoneLead"), [footerLinks()]); }
  function signedOut() { redraw = signedOut; screen(t("accEyebrow"), t("signedOut"), null, [el("p", { class: "cta-row" }, [link(t("backToSignIn"), "/login/", "btn btn-primary")]), footerLinks()]); }
  function requestReset() {
    var st = status();
    var form = el("form", { class: "auth-form", novalidate: "novalidate" }, [field("email", t("email"), "email", "username"), button(t("sendLink"), "btn-primary", null, "submit"), st]);
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var email = form.email.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { st.className = "auth-status err"; st.textContent = t("e_email"); return; }
      busy(form, true); st.className = "auth-status"; st.textContent = t("working");
      api("/auth/v1/recover?redirect_to=" + encodeURIComponent(ORIGIN + CFG.reset), { body: { email: email } }).then(sent, function (e) {
        if (e.status === 429 || String(e.code).indexOf("rate_limit") >= 0) { busy(form, false); st.className = "auth-status err"; st.textContent = t("e_rate"); }
        else if (e.code === "network") { busy(form, false); st.className = "auth-status err"; st.textContent = t("e_network"); }
        else sent(); // never reveal whether an account exists
      });
      function sent() { st.className = "auth-status ok"; st.textContent = t("requestSent"); }
    });
    screen(t("resetEyebrow"), t("requestTitle"), t("requestLead"), [form, el("p", { class: "auth-small muted", text: t("appleGoogleHint") }), footerLinks()]);
  }

  function accountPage() {
    screen(t("accEyebrow"), t("accTitle"), null, [el("p", { class: "auth-status", text: t("working") })]);
    freshSession().then(function (s) {
      if (!s) return go("/login/");
      return api("/auth/v1/user", { bearer: s.access_token }).then(function (u) {
        var methods = (u.app_metadata && u.app_metadata.providers) || (u.identities || []).map(function (i) { return i.provider; });
        var names = { google: "Google", apple: "Apple", email: t("email") };
        var planBox = el("div", { class: "auth-card" }, [el("h2", { text: t("plan") }), el("p", { class: "auth-status", text: t("working") })]);
        screen(t("accEyebrow"), t("accTitle"), null, [
          el("div", { class: "auth-card" }, [
            el("p", { class: "muted", text: t("signedInAs") }), el("p", { class: "auth-strong", text: u.email || "—" }),
            el("p", { class: "muted", text: t("methods") }), el("p", { text: methods.map(function (m) { return names[m] || m; }).join(" · ") })
          ]),
          planBox,
          el("div", { class: "auth-card" }, [
            el("p", { class: "cta-row" }, [el("a", { class: "btn btn-ghost", href: "https://apps.apple.com/account/subscriptions", rel: "noopener", text: t("manageSub") })]),
            el("p", { class: "auth-small muted", text: t("manageSubHint") })
          ]),
          el("div", { class: "auth-card" }, [el("h2", { text: t("deleteTitle") }), el("p", { text: t("deleteLead") }),
            el("p", {}, [el("a", { "data-support": "", href: "mailto:admin@transformationsolutions.site", text: "admin@transformationsolutions.site" })])]),
          el("p", { class: "cta-row" }, [button(t("signOut"), "btn-ghost", function (e) {
            e.target.disabled = true;
            closeSession(s.access_token).then(function () { clearSession(); signedOut(); });
          })]),
          footerLinks()
        ]);
        // Plan and AI credits: the same read-only endpoint the apps call.
        api("/functions/v1/api/v1/me", { bearer: s.access_token }).then(function (me) {
          var e = me.entitlement || {}, ai = me.ai || {};
          var kids = [el("h2", { text: t("plan") }), el("p", { class: "auth-strong", text: e.subscribed ? (e.tier_name || e.tier) : t("noPlan") })];
          if (e.subscribed && e.ends_at) kids.push(el("p", { class: "muted", text: t("planUntil", { date: fmtDate(e.ends_at) }) }));
          if (ai.monthly_credits > 0) {
            kids.push(el("p", { class: "muted", text: t("aiCredits") }));
            kids.push(el("p", { text: t("aiLeft", { left: fmtNum(ai.remaining_credits), total: fmtNum(ai.monthly_credits) }) }));
            if (ai.resets_at) kids.push(el("p", { class: "auth-small muted", text: t("aiResets", { date: fmtDate(ai.resets_at) }) }));
          }
          planBox.textContent = ""; kids.forEach(function (k) { planBox.appendChild(k); });
        }, function () { planBox.lastChild.className = "auth-status err"; planBox.lastChild.textContent = t("planUnavailable"); });
      }, function (e) {
        if (e.status === 401 || e.status === 403) { clearSession(); return go("/login/"); }
        failScreen(e);
      });
    }, failScreen);
  }

  // ------------------------------------------------------------------ language switch + start
  function langBar() {
    var bar = document.getElementById("auth-lang"); if (!bar) return;
    bar.textContent = "";
    LANGS.forEach(function (l) {
      var b = el("button", { type: "button", lang: l, "aria-pressed": l === lang ? "true" : "false", text: T[l].langName });
      b.addEventListener("click", function () { try { localStorage.setItem(LANG, l); } catch (e) {} lang = l; document.documentElement.lang = l; langBar(); rerender(); });
      bar.appendChild(b);
    });
  }
  var current = { login: loginPage, callback: callbackPage, reset: resetPage, account: accountPage }[view];
  // A language change draws the current screen again. One-time links are kept in P (memory only) and are not
  // used until the person presses a button, so drawing again never spends them.
  function rerender() { (redraw || current)(); }
  document.documentElement.lang = lang;
  langBar();
  if (current) current();
})();
