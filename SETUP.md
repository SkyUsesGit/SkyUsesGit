# Putting the squares profile on GitHub

Everything in this folder goes into one repository. GitHub shows its README on your profile page.

## 1. Fill in your details
Open `config.json` and change:
- `username`: your GitHub username
- the Instagram and LinkedIn links (or delete a link you don't want)
- anything else: tagline, the `about` git log lines, `stack`, `projects`

Then run `python generate.py` and open `preview.html` (or the "github-profile" preview) to check it.

## 2. Create the special repository
1. On GitHub: **+ → New repository**.
2. Name it **exactly your username** (GitHub then says "you found a secret!").
3. Make it **Public**. Don't add a README (this folder has one). Create.

## 3. Upload the files
Easiest: on the new repo page click **uploading an existing file**, then drag in everything from this folder,
including the `.github` folder, `assets`, `config.json`, `generate.py`, `photo.jpg` and `README.md`.
(`preview.html` and `SETUP.md` are optional.) Commit.

Or with git, from this folder:
```
git init -b main
git add .
git commit -m "Squares profile"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_USERNAME.git
git push -u origin main
```

## 4. Turn on the daily rebuild
1. Repo **Settings → Actions → General → Workflow permissions**: pick **Read and write permissions**, Save.
2. **Actions** tab → **Rebuild profile squares** → **Run workflow**.

It now runs every day and redraws the cards with your real numbers: contributions, streaks, commits, PRs,
issues, stars, repos, languages and your pinned repos (if you pin some; otherwise the `projects` in config.json).

Optional: to also count private contributions, make a classic token with the `read:user` scope and save it as a
repository secret named `PROFILE_TOKEN`.

## Better face
The pixel face is made from `photo.jpg`, cropped by `photo_crop` = [left, top, right, bottom] in pixels.
A close-up headshot against a plain background gives the cleanest face: replace `photo.jpg`, set `photo_crop`
around your head (or remove the line to use the whole photo), and run `python generate.py` again.
