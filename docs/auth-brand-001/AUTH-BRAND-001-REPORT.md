# AUTH-BRAND-001: branded sign-in on transformationstudio.site

9 Dec 2026 · branch `auth/brand-001` of the website repo (worktree `~/ts-website-auth`, from `main` 4dac87c), **not pushed** ·
**Nothing live has changed.** No Supabase setting, DNS record, Netlify deploy, app build or TestFlight upload was touched.
Separate from SEI-001: no app-repo code was changed and no protected branch was touched.

**Approval checkpoint.** Section 9 lists what to approve. Nothing goes live until you approve it.

---

## 1. Current sign-in audit

### 1.1 What exists today (read from the live project and the app code)

| Item | Today |
|---|---|
| Supabase project | `Transformation Studios App` (`wfpunqgvlvxyrbpyxnwv`, eu-west-1), status healthy, organisation plan **Free** |
| Accounts | 8 users: 5 with Google, 3 with Apple, 1 with email (some people have more than one method). 0 unconfirmed |
| Methods turned on | Google, Apple, email + password. Sign-ups allowed; email confirmation required (`mailer_autoconfirm: false`) |
| Site URL / allowed return links | As recorded on 25 Nov (AUTH-002): Site URL `https://transformationstudio.site`; `transformationstudios://`, `transformationstudios-ios://`, `transformationstudios-dev://`. **To confirm in the dashboard**: it needs your sign-in, and I didn't sign in for you |
| Server functions | `api` (plan, AI credits, AI tools), `apple-subscription`, `apple-link`, `delete-account`, `openai-check` |
| Email sender | Supabase's built-in sender: **delivers only to your Supabase team members**, a few per hour (Supabase docs, "Send emails with custom SMTP") |
| Website | Static Netlify site. `/login`, `/auth/callback`, `/account`, `/reset-password` all return **404** today. `www.` sends visitors to the bare domain (301) |

How each app signs in (unchanged by this work):

| | Google | Apple | Email |
|---|---|---|---|
| iPhone / iPad | System sign-in sheet → `transformationstudios-ios://auth-callback` (PKCE) | Native Apple sheet → id_token, no browser | Password in the app |
| Mac | Default browser → `http://127.0.0.1:<port>/auth-callback` (PKCE, AuthLoopback) | Same browser path | Password in the app |

### 1.2 Where customers see the Supabase address

| # | Where | What they see | Who |
|---|---|---|---|
| 1 | Google's account chooser | "Choose an account **to continue to wfpunqgvlvxyrbpyxnwv.supabase.co**" and "review wfpunqgvlvxyrbpyxnwv.supabase.co's Privacy Policy" (seen in the preview today) | Everyone using Google, every device |
| 2 | iPhone/iPad, before the Google sheet | iOS's standard prompt names the site being opened (supabase.co). Standard iOS behaviour; **to confirm on a device** | iPhone/iPad Google users |
| 3 | Browser address bar during the hops | `wfpunqgvlvxyrbpyxnwv.supabase.co/auth/v1/authorize` and `/callback`, for a second | Mac users (browser flow) and website sign-in |
| 4 | Emails | Sender is Supabase's; buttons link to `wfpunqgvlvxyrbpyxnwv.supabase.co/auth/v1/verify…` | Email users (and today only team members receive them at all) |
| 5 | Apple's web page | Not Supabase, but the Services ID text "Transformation Studios Web Sign In" | Mac Apple users |

Not visible: inside the apps, on the website, on the native Apple sheet.

### 1.3 Problems found on the way

1. **Password reset does not work for customers today**, for two reasons: (a) the built-in sender doesn't deliver to them; (b) even if it did, the app asks Supabase for a reset without a return page, so the link lands on the home page, which ignores it. The new `/reset-password/` page fixes (b); your own email sender fixes (a).
2. **Email confirmation links can open the wrong app copy on the Mac** (known since AUTH-002): they use `transformationstudios://`. The proposed template sends them to the website instead (section 3).

---

## 2. Branded preview (built, local only)

Four pages on the branch, in the approved design (same colours, Fraunces and DM Sans, same header and footer), made by
`tools/build_pages.py` like the other small pages, drawn by one new script `site/assets/js/auth.js`. Each page is in
**English, French, Spanish (Latin American) and German**: it follows the browser's language, with a language switch at the top.

| Page | What it does |
|---|---|
| `/login/` | Continue with Apple, Continue with Google, email + password, "Forgot your password?". Says at the top that app users don't need this page. **No sign-up here:** accounts are created in the app (avoids duplicate and half-made accounts) |
| `/auth/callback/` | Finishes a website Google/Apple sign-in (PKCE), shows email-confirmation and error results in plain words, forwards password-reset links to `/reset-password/` |
| `/account/` | Email, sign-in methods, plan and renewal date, AI credits left this month (read-only, from the same `api/v1/me` the apps use), Manage subscription (Apple), how to delete the account, Sign out |
| `/reset-password/` | With a link: choose a new password (8+ characters, typed twice), optional "also sign out on my other devices". Without a link: ask for one (never says whether an account exists) |

Screenshots (`docs/auth-brand-001/screens/`): `1-login-en-390.jpg`, `2-account-fr-390-sample-data.jpg` (sample data,
fetch stubbed in the preview tab; no real account), `3-reset-de-390.jpg`.

To look at it yourself: the preview config `auth-preview` (port 8795) serves the branch with the site's real security headers.

**Native apps are not sent through the website.** The apps keep signing in exactly as today; no app change is needed.

---

## 3. Exact proposed configuration changes (none applied)

### 3.1 Website (Netlify, on approval: merge `auth/brand-001` into `main`, which deploys)
Files: `site/assets/js/auth.js` (new), `site/login/`, `site/auth/callback/`, `site/account/`, `site/reset-password/` (new,
generated), `site/assets/css/site.css` (sign-in styles appended; no existing rule or hex value changed),
`tools/build_pages.py` (four page calls, optional script list), `netlify.toml`:
- CSP `connect-src 'self'` → `connect-src 'self' https://wfpunqgvlvxyrbpyxnwv.supabase.co` (the pages call Supabase; scripts still only from this site).
- `Cache-Control: no-store` and `X-Robots-Tag: noindex` on the four pages.

The other pages are regenerated byte-identical (git shows no change to privacy, terms, support, 404).

**transformationstudio.site and transformationsolutions.site are "the same site".** The sign-in pages belong on one
address (the one Supabase knows). Proposed for the solutions repo: four redirects `/login`, `/account`,
`/reset-password`, `/auth/*` → `https://transformationstudio.site/…` (301), nothing else. Not prepared yet: tell me if you want it.

### 3.2 Supabase › Authentication › URL Configuration
- **Add** to Redirect URLs (exact, no wildcards):
  - `https://transformationstudio.site/auth/callback/`
  - `https://transformationstudio.site/reset-password/`
- **Keep** the Site URL `https://transformationstudio.site` and **keep** every existing `transformationstudios*://` entry.
  127.0.0.1 (Mac) needs no entry.

### 3.3 Supabase › Authentication › Emails › Templates (files in `docs/auth-brand-001/email-templates/`)
| Template | Button now goes to | Today |
|---|---|---|
| Confirm signup | `https://transformationstudio.site/auth/callback/?token_hash={{ .TokenHash }}&type=email` | supabase.co link → `transformationstudios://` |
| Reset password | `https://transformationstudio.site/reset-password/?token_hash={{ .TokenHash }}&type=recovery` | supabase.co link → home page (broken) |
| Change email address | `https://transformationstudio.site/auth/callback/?token_hash={{ .TokenHash }}&type=email_change` | supabase.co link |

Subjects in `SUBJECTS.md`. Each email shows all four languages briefly (Supabase sends one template to everyone and the
app doesn't store a language); the page it opens is fully in the reader's language.

**Decision for you (confirm-signup):** with the new template, a person who confirms their email is told "go back to the
app and sign in"; the app's password sign-in then works (the apps already handle "confirm your email first"). Today the
link tries to open the app and sign in directly, which on a Mac can open the wrong copy. I recommend the new template.
The alternative is to keep today's confirm-signup template and only change the reset template.

### 3.4 Supabase › Authentication › Emails › SMTP (free, required for any email to reach customers)
Use the Google Workspace you already pay for: host `smtp.gmail.com`, port 587, user = a Workspace mailbox, password = an
**app password** for that mailbox (you create it; I never handle it), sender name `Transformation Studio`, sender
address an alias such as `no-reply@` on a domain the Workspace already sends for. Aliases cost nothing; a new paid
mailbox is not needed. No DNS change if that domain's SPF already includes Google (to check before, not change).
Keep the email rate limit low at first (Supabase starts custom SMTP with a low limit; raise it only if needed).

### 3.5 Google Cloud › Google Auth Platform › Branding (free) for OAuth client `968185668019-…`
App name `Transformation Studio`, logo (the app icon, 120×120), support email, home page `https://transformationstudio.site`,
privacy `https://transformationstudio.site/privacy/`, terms `https://transformationstudio.site/terms/`, authorised domains
`transformationstudio.site` and `supabase.co`. Then **Verify branding** (Google may ask for Search Console domain
verification, which is a DNS TXT record: that one is your call and not part of this approval).
Until verified, Google keeps showing the supabase.co address. After verification it shows the app name and logo; the
supabase.co address may still appear as the destination in some Google views (only the paid custom domain removes it).

### 3.6 Apple Developer › Identifiers › Services IDs › `app.transformationstudios.web` (free)
Description "Transformation Studios Web Sign In" → `Transformation Studio`. Return URL stays
`https://wfpunqgvlvxyrbpyxnwv.supabase.co/auth/v1/callback`. Native iPhone/iPad Apple sign-in is unaffected.

---

## 4. Free-plan limits

| Want | On the Free plan? |
|---|---|
| Branded pages for website sign-in, confirmation, reset, account | **Yes** (this branch) |
| Branded email wording and design | **Yes** (templates) |
| Emails reaching customers, sender name "Transformation Studio" | **Yes, with your own SMTP** (Workspace, already paid) |
| Google page shows "Transformation Studio" | **Yes**, after Google's free branding verification |
| Apple page shows "Transformation Studio" | **Yes** (Services ID text) |
| `auth.transformationstudio.site` instead of `wfpunqgvlvxyrbpyxnwv.supabase.co` | **No.** Custom domains and vanity subdomains are a paid add-on for paid plans only |

**Where the Supabase address stays visible on Free:** the address bar during Google/Apple hops (a second), possibly
Google's chooser as the destination, and the iOS prompt before the Google sheet. Not in emails once the templates change.

---

## 5. Security and compatibility

| Requirement | How it's met |
|---|---|
| OAuth + PKCE | Website Google/Apple use PKCE S256; the secret stays in the tab (sessionStorage) and is deleted on use. A code arriving without it is **not sent** ("started somewhere else"). The apps' PKCE and id_token flows are untouched |
| No secrets exposed | Only the **publishable** key (`sb_publishable_…`, the one already inside the apps) is in the page. No service key, no OpenAI key. Tokens never go in URLs we make; one-time links and tokens are removed from the address bar before anything else runs |
| Web session | sessionStorage only (gone when the tab closes), no cookies, no localStorage tokens. Sign out revokes the session at Supabase. Sessions made only to finish an email link are revoked straight away |
| Open redirects | The pages only ever send people to fixed paths on this site. No `next=`/`redirect=` parameter is read. Supabase only accepts the two exact new return links |
| Auth loops | No automatic retry anywhere; every failure ends on a page with "Back to sign in". /account → /login only when there is no session; /login → /account only with one |
| Mail scanners | Confirmation and reset links are only used when the person presses the button, so a scanner opening the link can't use it up |
| Account guessing | "Forgot password" gives the same answer whether or not the account exists |
| Duplicate accounts | No sign-up on the website. Google and Apple on the web use the same Supabase providers, so the same Google account or Apple ID reaches the same user (Apple IDs are per developer team, shared by the app and the Services ID). Email + password goes to the existing account |
| XSS | `script-src 'self'` unchanged; the script builds everything with `textContent`, never HTML from outside |
| Proxy | None. The pages call Supabase directly; nothing hides or relays the Supabase domain |
| Existing users, sessions, subscriptions, AI credits, RLS | Untouched: no database, policy, function or provider change. `/account` only reads `api/v1/me` (already open to browsers) |
| Native apps, TestFlight | Untouched. Their return links stay in the allow list; Site URL unchanged |

Residual risks: password minimum is 8 on the website and 6 in the apps and on the server (raising the server minimum
later needs an app change first); website sign-in is new surface (small: read-only account page, no deletion on the web).

---

## 6. Validation results (9 Dec, local preview with the site's real CSP)

| Check | Result |
|---|---|
| All four pages load, no script errors, no CSP blocks | ✓ (one bug found and fixed during testing) |
| Live Supabase reachable from the page under the new CSP | ✓ (fake link → live server's "expired" answer shown) |
| Google button | ✓ Supabase sends Google `redirect_to=…/auth/callback/` with PKCE; stopped at Google's chooser |
| Code without a PKCE secret | ✓ not sent, "This sign-in started somewhere else" |
| Cancelled at provider (`#error=access_denied`) | ✓ "Sign-in was cancelled.", address bar cleaned |
| Reset link arriving at /auth/callback | ✓ forwarded to /reset-password/, link removed from the address bar |
| Email confirm with an expired link, in French after switching language mid-page | ✓ state kept, French error |
| Reset: mismatch, too short, expired link (German) | ✓ all three messages |
| Reset request: invalid email (Spanish) | ✓ |
| /account without a session | ✓ goes to /login/ |
| /account with sample data (French) | ✓ plan, renewal date, 112 of 150 AI credits, dates in local format |
| Widths 390 / 1440, no sideways scroll | ✓ (German, the longest, included) |
| Existing pages unchanged after regenerating | ✓ |

**Not tested (needs live config or you):** a real Google/Apple/email sign-in on the website (the return link isn't
allowed until 3.2, and I don't enter passwords), a real reset email (needs SMTP), the Google/Apple branding changes,
an iPhone check of prompt #2. I didn't submit the email/password form against the live server: that would send a
password to a host other than the local preview. These are the post-activation checks in section 8.

---

## 7. Rollback plan

| Change | Undo | Time |
|---|---|---|
| Website | Netlify › Deploys › previous deploy › "Publish deploy" (instant), or revert the merge commit | 1 min |
| Redirect URLs | Remove the two `https://transformationstudio.site/…` entries | 1 min |
| Email templates | **Before** editing, copy each current template into a note; paste back to undo | 2 min |
| SMTP | Turn "Enable custom SMTP" off (back to the built-in sender) | 1 min |
| Google branding | Edit the fields back (verification can't be "un-done" but is harmless) | 5 min |
| Apple Services ID text | Edit the description back | 1 min |

None of these touch accounts, sessions or subscriptions, so undoing them can't sign anyone out.

---

## 8. Activation order and checks (after your approval)

1. Website: push the branch, then merge to `main` (Netlify deploys). Check the four live pages and that the home page is unchanged.
2. Supabase: add the two redirect URLs.
3. Website sign-in test with **your** Google account, then Apple (you type the passwords), then /account and Sign out.
4. SMTP (you create the app password) → send yourself a reset from `/reset-password/` → finish it → sign in in the app with the new password.
5. Email templates (copy the old ones first) → repeat step 4; test a sign-up confirmation with a spare address.
6. Google branding + verification; Apple Services ID text.
7. Regression on the apps: iPhone Google + Apple, Mac Google + Apple (Mac 127.0.0.1 path), quit and reopen still signed in, plan and AI credits unchanged.

## 9. What I need from you

**Approve or change** (one answer for the lot is fine):
- A. Website pages: merge `auth/brand-001` to `main` (goes live).
- B. Supabase redirect URLs (3.2).
- C. Email templates (3.3): all three (recommended), or reset only.
- D. Solutions site: four redirects to transformationstudio.site (3.1), or leave it.

**Manual actions only you can do** (passwords, consoles, DNS):
- Sign in to the Supabase dashboard (or let me read it in the browser pane once you're signed in) so I can confirm the live Site URL and redirect list before changing anything.
- Workspace app password and sender alias for SMTP (3.4).
- Google branding and verification (3.5); any DNS TXT record Google asks for is a separate decision.
- Apple Services ID description (3.6).
- Real sign-in tests (section 8, steps 3–7).

## 10. Monthly cost

**€0 / $0 added.** Supabase stays on Free; Netlify static pages on the existing site; SMTP through the Google Workspace
you already pay for (an alias, not a new mailbox); Google and Apple branding are free. Nothing in this branch can turn on
a paid feature.

## 11. Later, optional: `auth.transformationstudio.site` (not activated, not prepared in any console)

Per Supabase's docs today: needs a paid plan (Pro, $25/month) plus the Custom Domain add-on ($10/month, billed hourly,
not covered by the spend cap), so about **$35/month**. Steps when you decide: upgrade the organisation; add the
custom domain (CNAME `auth` → the project, plus a TXT verification record at WordPress.com); activate; add
`https://auth.transformationstudio.site/auth/v1/callback` to the Google client and the Apple Services ID return URLs
**before** switching; then change the apps' `SUPABASE_HOST` (iPhone `Base.xcconfig`, Mac `Config/Supabase.env`) and
`auth.js`'s address in a release. The old `supabase.co` address keeps working, so older app versions stay signed in.
