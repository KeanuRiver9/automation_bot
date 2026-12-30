# Daily Long-Format YouTube Bot — MathonGo (`MG27P89`) + `pdftocbt.in`

100% free automated pipeline that generates a **1920×1080 (16:9) long-format YouTube video (~2–3 minutes)** plus a **1280×720 custom thumbnail** and **auto-timed YouTube chapters**, then uploads it daily to your YouTube channel via **GitHub Actions**.

## What It Generates Each Day
* **16:9 Full HD Video (1920×1080):** Widescreen presentation slides with a persistent right-hand promo card displaying coupon code **`MG27P89`** and **`pdftocbt.in`**, plus a dedicated step-by-step discount slide and closing CTA.
* **Free Neural Voiceover:** Narrated with [`edge-tts`](https://github.com/rany2/edge-tts) (`en-IN-NeerjaNeural`) — ₹0 cost, no API key.
* **Custom 1280×720 Thumbnail:** Automatically rendered and uploaded alongside the video.
* **Auto-Timed YouTube Chapters:** Exact `0:00` chapter timestamps computed from each slide's narration length and added to the video description.
* **Zero Hosting Cost:** Runs on [GitHub Actions](https://docs.github.com/en/actions/concepts/billing-and-usage) free tier and uploads via the free [YouTube Data API v3](https://developers.google.com/youtube/data/guides/quota_and_compliance_audits) (where [unverified projects can publish publicly](https://developers.google.com/youtube/data/guides/implementation/videos)).

---

## Setup (10 Minutes, One Time)

### 1. Enable YouTube Data API v3 in Google Cloud
1. Open [Google Cloud Console](https://console.cloud.google.com/) → create a new project.
2. Go to **APIs & Services → Library** → enable **YouTube Data API v3**.
3. Go to **APIs & Services → OAuth consent screen**:
   * Select **External**, add scope `https://www.googleapis.com/auth/youtube.upload`.
   * Click **Publish App** (move from *Testing* to *In Production*) so your refresh token does not expire after 7 days.
4. Go to **APIs & Services → Credentials → Create Credentials → OAuth client ID → Desktop app**.
5. Download the JSON file and save it as `client_secret.json` in this folder.

### 2. Get Your Refresh Token Locally
```bash
pip install -r requirements.txt
python auth_setup.py
```
Sign into your YouTube channel's Google account (click **Advanced → Continue** if prompted on the personal app warning), then copy the 3 printed values and delete `client_secret.json`.

### 3. Preview Locally First (Optional)
```bash
python generate_and_upload.py --skip-upload
```
Check `out/daily_long_video.mp4` and `out/thumbnail.png` before turning on live uploads.

### 4. Push to a Private GitHub Repo & Add Secrets
1. Push all files (including `.github/workflows/daily_upload.yml`) to a **private** GitHub repository.
2. Go to **Settings → Secrets and variables → Actions → New repository secret** and add:
   * `YOUTUBE_CLIENT_ID`
   * `YOUTUBE_CLIENT_SECRET`
   * `YOUTUBE_REFRESH_TOKEN` (Channel 1: `MG27P89` + `https://www.pdftocbt.in/mathongo.html`)
   * `YOUTUBE_REFRESH_TOKEN_CH2` (Channel 2: `MG27M7G` + `mathongo.me`)
   * `YOUTUBE_REFRESH_TOKEN_CH3` (Channel 3: `MG27VQL` + `prepcompass.online`)
   * `YOUTUBE_REFRESH_TOKEN_CH4` (Channel 4: `MG276VH` + `https://jeemocklab.in/mathongo-coupon-code`)
3. Open the **Actions** tab → **Daily MathonGo Long-Format YouTube Video** → **Run workflow** (choose `unlisted` or `private` for your first test).

After that, it runs automatically **twice a day** at **9:47 AM IST** (`17 4 * * *` UTC) and **5:47 PM IST** (`17 12 * * *` UTC) across all 4 channels with distinct topics, voices, color themes, and thumbnail creatives.
