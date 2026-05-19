# GitHub Repository Setup Checklist

Follow these steps after the first commit to configure the repository correctly on GitHub.

---

## 1. Create the Remote Repository

1. Go to https://github.com/new
2. Set **Repository name** to `linkedin-optimizer`
3. Choose **Private** (recommended — the README contains your API key template)
4. Leave all checkboxes **unchecked** (no auto-generated README, .gitignore, or licence)
5. Click **Create repository**

---

## 2. Push the Local Repo

```bash
cd linkedin-optimizer

git remote add origin https://github.com/<your-username>/linkedin-optimizer.git
git branch -M main
git push -u origin main
```

---

## 3. Add Repository Secret — API Key

The CI workflow and any deployment need `ANTHROPIC_API_KEY` as a GitHub Secret
(never hardcoded in the repo).

1. Go to **Settings → Secrets and variables → Actions**
2. Click **New repository secret**
3. Name: `ANTHROPIC_API_KEY`
4. Value: your key from https://console.anthropic.com
5. Click **Add secret**

---

## 4. Enable GitHub Actions

1. Go to the **Actions** tab
2. If prompted, click **I understand my workflows, go ahead and enable them**
3. The `quality.yml` workflow triggers automatically on every push and PR

---

## 5. Branch Protection — main

Prevents accidental direct pushes to `main` and enforces CI green before merge.

1. Go to **Settings → Branches → Add branch protection rule**
2. Branch name pattern: `main`
3. Enable:
   - [x] Require a pull request before merging
   - [x] Require status checks to pass before merging
     - Search for and add: `lint`
   - [x] Do not allow bypassing the above settings
4. Click **Create**

---

## 6. Recommended Labels (optional)

Add these labels for clean PR tracking:

| Name | Colour | Use |
|------|--------|-----|
| `bug` | `#d73a4a` | Something isn't working |
| `enhancement` | `#a2eeef` | New feature or improvement |
| `chore` | `#e4e669` | Dependency updates, config |
| `analysis` | `#0075ca` | Prompt / model changes |

Go to **Issues → Labels → New label** to create them.

---

## 7. Done — Verify

- [ ] `git push` succeeded and the branch appears on GitHub
- [ ] `ANTHROPIC_API_KEY` is listed under Actions Secrets
- [ ] The `quality.yml` workflow ran and passed (Actions tab → Code Quality)
- [ ] Branch protection rule is active on `main`
