# Branch Sync Guide: `balabhadra/deployment` → Your `main`

This guide explains how to copy the `balabhadra/deployment` branch from the source repository into your own GitHub repository's `main` branch, and how to keep it synced for future updates.

## Prerequisites
- A GitHub account.
- Git installed locally.
- An **empty** repository created on your GitHub account (e.g., `ted-talks-recommender`). Do not initialize it with a README, `.gitignore`, or license, so the first push is clean.

---

## Method 1: Copy via Git & Sync (Recommended)

### Step 1: Clone the Specific Branch
Clone only the `balabhadra/deployment` branch from the source repository.

```bash
git clone --single-branch --branch balabhadra/deployment https://github.com/springboardmentor098/TED-TALK-RECOMMENDATION-SYSTEM.git
cd TED-TALK-RECOMMENDATION-SYSTEM
```

### Step 2: Point to Your Repository and Rename the Branch
Change the remote to your own repository and rename the branch to `main`.

```bash
# Replace with your actual GitHub username and repository name
git remote set-url origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
git branch -M main
git push -u origin main
```

### Step 3: Add the Source as Upstream (For Syncing)
Add the original repository as `upstream` so you can pull future updates.

```bash
git remote add upstream https://github.com/springboardmentor098/TED-TALK-RECOMMENDATION-SYSTEM.git
```

**Verification:** Run `git remote -v`. You should see:
- `origin` pointing to your repository.
- `upstream` pointing to `springboardmentor098/TED-TALK-RECOMMENDATION-SYSTEM.git`.

---

## How to Sync Future Updates

If the source repository (`balabhadra/deployment`) receives new commits, sync them into your `main` branch with:

```bash
git switch main
git pull --ff-only upstream balabhadra/deployment
git push origin main
```

**Verification:** Run `git log -n 3 --oneline` and verify the top commit matches the latest commit on `balabhadra/deployment`.

> **Note on local commits:** If you add your own commits to `main`, `git pull --ff-only` will stop rather than overwrite them. Use `git pull --rebase upstream balabhadra/deployment` before `git push origin main`.

---

## Important Reminders

- **Processed artifacts:** `data/processed/` is gitignored because large files (such as `ted_talks_cleaned.csv` and `cosine_sim_exp3.npy`) exceed 100 MB. Essential artifacts are fetched from Hugging Face Datasets on the first run, or regenerated via notebooks (`03` through `08`). See `deployment.md` for details.
- **Deployment:** Follow `deployment.md` to set up the Hugging Face dataset and deploy the app on Streamlit Community Cloud.