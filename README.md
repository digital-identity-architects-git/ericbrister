# Eric Brister — Portfolio & Résumé Website

A clean, fast, single-page personal site for **Eric Brister**, SEO & Content
Strategist (*Digital Identity Architects*). Branded in **blue / silver / white**,
built as static HTML/CSS/JS with no build step, and deployed to any FTP web host
via GitHub Actions.

```
public/                 ← the website (this is what gets deployed)
  index.html            ← dark homepage (work, method, brief, samples, research, contact)
  resume/index.html     ← résumé page
  portfolio.html, contact.html  ← redirects to the homepage sections
  favicon.svg
  assets/
    css/site.css        ← all styles; palette in :root
    js/site.js          ← particle network, menu, scroll reveal
.github/workflows/
  deploy.yml            ← FTP deploy pipeline
```

## Deploying: what to save the FTP variables as

The deploy workflow (`.github/workflows/deploy.yml`) reads your FTP credentials
from **GitHub Actions secrets**. In your repo, go to:

**Settings → Secrets and variables → Actions → *Secrets* tab → New repository secret**

Create these secrets (names must match exactly):

| Secret name    | What to put in it                          | Example              |
| -------------- | ------------------------------------------ | -------------------- |
| `FTP_HOST`     | Your FTP host / server address (`FTP_SERVER` also works) | `ftp.yourdomain.com` |
| `FTP_PORT`     | Optional FTP port; defaults to 21          | `21`                 |
| `FTP_USERNAME` | Your FTP account username / login          | `eric@yourdomain.com`|
| `FTP_PASSWORD` | Your FTP account password                  | `••••••••`           |

> Get these exact values from your web host (cPanel → *FTP Accounts*, or your
> hosting welcome email). Secrets are encrypted and never shown in logs.

### Optional settings (use *Variables*, not Secrets)

On the same page, under the ***Variables*** tab, you can optionally add:

| Variable name    | Purpose                                              | Example          |
| ---------------- | ---------------------------------------------------- | ---------------- |
| `FTP_SERVER_DIR` | Folder on the host to publish into                   | `/public_html/`  |
| `FTP_PROTOCOL`   | Set to `ftps` for explicit TLS (if your host allows) | `ftps`           |

If you don't set `FTP_SERVER_DIR`, files land in the FTP root. On most cPanel
hosts you'll want `/public_html/`.

## How a deploy runs

- Push to the repository's **default branch** → the site auto-publishes.
  (The workflow deploys from whatever branch GitHub marks as default, so it
  works whether that branch is named `main` or something else.)
- Or trigger it manually: **Actions → Deploy website via FTP → Run workflow**.

> **First-time setup:** a deploy only runs *after* a push lands on the default
> branch (or you run it manually). If the site has never appeared, confirm the
> `FTP_*` secrets are set (see above) and that your domain points to that
> FTP host — then merge a change or use *Run workflow* to publish.

Only the contents of `public/` are uploaded, so the workflow file and README
stay out of your live site.

## Local preview

No tooling required — open `public/index.html` in a browser, or serve it:

```bash
cd public && python3 -m http.server 8000
# then visit http://localhost:8000
```

## Editing content

Copy lives in `public/index.html` and `public/resume/index.html`. Colors and
styling live in `public/assets/css/site.css` under the `:root` palette.
