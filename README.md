# Daily Tech News Podcast Automation

This project automatically generates a daily tech news podcast at 3 PM PT using news from the last 24 hours.

## Features
*   **Automated Sourcing:** Fetches news from TechCrunch, The Verge, Ars Technica, and more via RSS.
*   **Intelligent Selection:** Uses Gemini Pro to select the 8-10 most significant stories.
*   **Executive Summaries:** Generates 200-word summaries and technical implications for each story.
*   **High-Quality Audio:** Uses OpenAI TTS (Alloy voice) for a natural-sounding podcast.
*   **Fully Automated:** Runs on GitHub Actions and hosts audio/RSS via GitHub Pages.

## Setup Instructions

### 1. Repository Setup
1.  Create a new private or public repository on GitHub.
2.  Push this project code to your repository.
3.  Go to **Settings > Pages** and enable GitHub Pages on the `main` branch.

### 2. API Keys
You will need two API keys:
*   **Gemini API Key:** Get it from [Google AI Studio](https://aistudio.google.com/).
*   **OpenAI API Key:** Get it from the [OpenAI Dashboard](https://platform.openai.com/).

Add these as **GitHub Secrets**:
1.  Go to **Settings > Secrets and variables > Actions**.
2.  Add `GEMINI_API_KEY`.
3.  Add `OPENAI_API_KEY`.

### 3. Permissions
Ensure the GitHub Action has write permissions to push the audio files and RSS feed back to the repository:
1.  Go to **Settings > Actions > General**.
2.  Under **Workflow permissions**, select **Read and write permissions**.

### 4. Customization
You can customize the podcast title, feeds, and voice in `config.json`.

## How it Works
1.  The GitHub Action triggers daily at 3 PM PT.
2.  `generate_podcast.py` fetches RSS feeds and selects the best stories.
3.  Gemini generates the script.
4.  OpenAI TTS generates the audio.
5.  `pydub` combines the audio chunks.
6.  `podcast.xml` is updated with the new episode.
7.  The changes are pushed to GitHub, and GitHub Pages hosts the file.

## Podcast URL
Once set up, your podcast RSS feed will be available at:
`https://<your-username>.github.io/<repo-name>/podcast.xml`

You can add this URL to Apple Podcasts, Spotify, or any other podcast player.
