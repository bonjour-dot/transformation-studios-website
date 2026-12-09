# AUTH-BRAND-001: settings before activation (read live, 9 Dec 2026)

Read from the Supabase dashboard (project `wfpunqgvlvxyrbpyxnwv`) and Netlify before any change. To roll back, put
these values back. No secret, key or password is recorded here.

## Supabase › Authentication › URL Configuration
- Site URL: `https://transformationstudio.site`
- Redirect URLs (3): `transformationstudios-ios://auth-callback`, `transformationstudios-dev://auth-callback`, `transformationstudios://auth-callback`

## Supabase › Authentication › Sign In / Providers › Email
- Allow new users to sign up: on · Allow manual linking: off · Allow anonymous sign-ins: off · Confirm email: on
- Email provider: on · Secure email change: on · Secure password change (recent login): off · Require current password: off
- Leaked password protection: off (Pro only) · Email OTP / magic link: on
- Minimum password length: 6 · Email OTP expiration: 3600 s · OTP length: 8
- Google and Apple providers: on (not changed by this work; not re-read)

## Supabase › Authentication › Emails
- Custom SMTP: **off** (built-in sender)
- Templates: **Supabase defaults** (not editable without custom SMTP). Defaults, as documented by Supabase:
  - Confirm signup: `<h2>Confirm your signup</h2><p>Follow this link to confirm your user:</p><p><a href="{{ .ConfirmationURL }}">Confirm your mail</a></p>`
  - Reset password: `<h2>Reset Password</h2><p>Follow this link to reset the password for your user:</p><p><a href="{{ .ConfirmationURL }}">Reset Password</a></p>`
  - Change email: `<h2>Confirm Change of Email</h2><p>Follow this link to confirm the update of your email from {{ .Email }} to {{ .NewEmail }}:</p><p><a href="{{ .ConfirmationURL }}">Change Email</a></p>`

## Supabase › Authentication › Rate Limits
- Emails 2/h · SMS 30/h · Token refresh 150/5 min · Verify 30/5 min · Anonymous 30/h · Sign-in/up 30/5 min · Web3 30/5 min
- Minimum interval per user (custom SMTP only): 60 s

## Netlify (project `transformation-studios`)
- Live deploy before activation: `6b08603d59b68489864b308f`, commit `4dac87c` (main), published 26 Nov 2026.
  Rollback: https://app.netlify.com/projects/transformation-studios/deploys/6b08603d59b68489864b308f › "Publish deploy".

## Fast rollback, in order
1. Netlify: publish deploy `6b08603d…` (above).
2. Supabase URL Configuration: delete the two `https://transformationstudio.site/…` redirect URLs.
3. Supabase Emails: turn "Enable custom SMTP" off (emails go back to the built-in sender and default templates).
None of these sign anyone out or touch accounts, subscriptions or AI credits.
