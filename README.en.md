# Filmow to Trakt

[Português](README.md) | **English**

![Python](https://img.shields.io/badge/python-3.12%2B-blue)

A simple web scraper that extracts the watched movies from a public Filmow profile and turns them into a CSV file ready to be imported into Trakt.

Filmow does not provide a public API, so scraping the watched pages is an alternative way to retrieve your movie history and move it to another service.

> **Watch and rating dates:** Filmow does not expose when each movie was watched. The script uses the current date and time when it generates the files, so every movie will be imported into Trakt as watched and rated on that same date and time. Not found movies will be added to the not-found file. Check it if you want to add them manually to trakt.

> **Heads-up:** The Trakt import format used by this project requires an IMDb ID, but most free IMDb APIs are either outdated or paid. This project resolves IMDb IDs by scraping the corresponding movie page on [TheTVDB](https://www.thetvdb.com/). It is not perfect, but it works for the vast majority of titles. In a test with a 600-movie library, around **5%** of the movies could not be matched this way.

---

## What it does

1. Opens `https://filmow.com/usuario/<username>/filmes/ja-vi/` and walks through its pages.
2. Extracts the movie data and your rating from each movie page.
3. Converts the Filmow rating from a 1–5 star scale into Trakt's 1–10 scale (`stars × 2`).
4. Looks up each movie on TheTVDB to find its IMDb ID.
5. Writes the intermediate JSON/CSV files and the final `trakt.csv`.

## How it works

- Iterates through every page of your Filmow **watched movies** list.
- Visits each movie page and extracts its Portuguese and English titles, release year, alternative titles, Filmow URL and your personal rating (when available).
- Searches for each movie's IMDb ID using TheTVDB, trying the English title first and then alternative titles and the Portuguese title.
- Generates JSON and CSV files with the extracted data.
- Generates a ready-to-import `trakt.csv` file containing only the movies for which an IMDb ID was found. The `watched_at` and `rated_at` values are set to the date and time the script runs.
- Writes a log with the movies that could not be matched.

## Requirements

- **Python 3.12 or newer**
- `beautifulsoup4` (>= 4.12.0)
- `httpx` (>= 0.27.0)
- `lxml` (>= 5.0.0)
- `python-dotenv` (>= 1.0.0)

All dependencies are listed in `requirements.txt` and installed in the next step.

The IMDb lookup pauses for 2 seconds between movies, so a large library takes a while. As a reference, 600 movies take at least around 20 minutes.

## Installation

### 1. Download the repository

Using Git:

```bash
git clone https://github.com/DomingosDSA/filmow-to-trakt.git
cd filmow-to-trakt
```

Or, from the GitHub page, click **Code → Download ZIP**, extract the archive and open a terminal inside the extracted folder.

### 2. Create and activate a virtual environment

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

> If PowerShell blocks the activation script, allow it for the current session with `Set-ExecutionPolicy -Scope Process Bypass` and run the activation command again.

**Windows (Command Prompt)**

```bat
python -m venv venv
venv\Scripts\activate.bat
```

**If `pip` is not available after activating the virtual environment**

Bootstrap it with:

```bash
python3 -m ensurepip --upgrade
```

On Windows, use:

```powershell
python -m ensurepip --upgrade
```

Then verify the installation with `python -m pip --version` (or `python3 -m pip --version`). If `ensurepip` is also missing on Linux, install the virtual environment package for your distribution — for example, `sudo apt install python3-venv` on Debian/Ubuntu — and recreate the virtual environment.

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your Filmow username

Open the `.env` file and replace the placeholder with your Filmow username:

```env
USERNAME="your-filmow-username"
```

Use the username that appears in your profile URL, for example `https://filmow.com/usuario/<username>/`.

> **The `.env` file may be hidden.** Files starting with a dot are hidden by default in most file managers:
>
> - **Windows:** File Explorer → **View** → **Show** → **Hidden items**
> - **macOS:** press <kbd>Cmd</kbd> + <kbd>Shift</kbd> + <kbd>.</kbd>
> - **Linux (GNOME Files):** press <kbd>Ctrl</kbd> + <kbd>H</kbd>
>
> If the file is not there, create a file named `.env` next to `main.py` with the line shown above.

### 5. Run the script

**Linux / macOS**

```bash
python3 main.py
```

**Windows**

```powershell
python main.py
```

Wait until the script prints the final **Job Done!** message. The generated files will be inside the `output/` folder.

## Output files

All files are written to the `output/` folder, prefixed with your Filmow username:

| File | Contents |
| --- | --- |
| `output/<username>-movies.json` | Every scraped movie, before the IMDb lookup (the `imdb_id` field is `null`). |
| `output/<username>-movies.csv` | The same data in CSV format. |
| `output/<username>-movies-imdb.json` | The same movies after the IMDb lookup, including the resolved `imdb_id` (`null` when not found). |
| `output/<username>-not-found.txt` | The movies that could not be matched to an IMDb ID. |
| `output/<username>-trakt.csv` | The final file to import into Trakt. It contains only movies with an IMDb ID and is ready to upload — no editing required. |

### Sample `movies-imdb.json`

```json
[
  {
    "title_pt": "Matrix",
    "title_en": "The Matrix",
    "year": "1999",
    "alt_titles": [["Matrix", "Brasil"]],
    "user_rating": 10,
    "filmow_url": "https://filmow.com/...",
    "imdb_id": "tt0133093"
  }
]
```

### Sample `trakt.csv`

```csv
imdb_id,type,watched_at,watchlisted_at,rating,rated_at
tt0133093,movie,2026-12-03T14:30:00Z,,10,2026-12-03T14:30:00Z
tt0109830,movie,2026-12-03T14:30:00Z,,,2026-12-03T14:30:00Z
```

## Importing into Trakt

1. Sign in to [Trakt](https://trakt.tv/) in a browser.
2. Go to [Settings → Data](https://trakt.tv/settings/data).
3. Open the **Import** section and choose the **CSV** option.
4. Upload `output/<username>-trakt.csv`.
5. Review the import summary. Trakt skips movies you have already watched or rated, so running the import again does not duplicate your history.

## Notes and limitations

- **Watch dates use the current date and time.** Filmow does not expose when each movie was watched, so `watched_at` and `rated_at` are set to the date and time the CSV is generated. When imported, every movie will appear in Trakt as watched and rated at that same moment.
- **Only matched movies are imported.** Movies without an IMDb ID are listed in `<username>-not-found.txt` and skipped in `trakt.csv`. You can add those manually on Trakt if you want.
- **Ratings are converted automatically.** A 5-star Filmow rating becomes 10 on Trakt, a 4-star rating becomes 8, and so on.
- **Only movies are exported.** TV shows and episodes are not supported.
- **There is no resume support.** If the script is interrupted, run it again from the beginning.
- **IMDb matching can fail** for ambiguous titles, localized releases, or pages that changed on TheTVDB. The not-found log is the place to check.
- **The scraper depends on Filmow's HTML.** If Filmow changes its page structure, extraction may stop working.

## Troubleshooting

**`ModuleNotFoundError: No module named 'bs4'` (or similar)**

The virtual environment is not active or the dependencies were not installed. Activate it and run:

```bash
pip install -r requirements.txt
```

**Timeouts or HTTP 403 errors**

Filmow may be rate-limiting your requests. Open `filmow_extractor.py` and uncomment the delay on this line:

```python
# time.sleep(3) # Uncomment this if you are facing timeouts.
```

Then run the script again.

**No movies found**

- Double-check the username in `.env`.
- Make sure your Filmow watched list is public.
- Confirm that your profile URL matches `https://filmow.com/usuario/<username>/filmes/ja-vi/`.

**The wrong username is used on Windows**

Windows already defines a system environment variable named `USERNAME`, and `python-dotenv` does not overwrite variables that already exist. If the script ignores the value in `.env`, clear that variable for the current terminal session before running the script:

```powershell
Remove-Item Env:USERNAME
python main.py
```

Or, in Command Prompt:

```bat
set USERNAME=
python main.py
```

**Some movies are missing from `trakt.csv`**

Check `<username>-not-found.txt`. Those titles could not be matched to an IMDb ID through TheTVDB and need to be added to Trakt manually.

## Project structure

```text
filmow-to-trakt/
├── .env                  # Your Filmow username
├── .gitignore
├── README.md             # Portuguese version (default)
├── README.en.md          # English version
├── filmow_extractor.py   # Scrapes the Filmow watched pages
├── imdb.py               # Resolves IMDb IDs through TheTVDB
├── main.py               # Entry point
├── movie.py              # Movie data model
├── requirements.txt
├── trakt.py              # Builds the Trakt CSV
├── utils.py              # Shared scraping and formatting helpers
└── output/               # Generated files
    └── ignore.txt
```

## Disclaimer

This project is intended for personal use, to export your own watched movie history. It is not affiliated with Filmow, TheTVDB or Trakt. Use it responsibly and in accordance with the terms of service of the sites involved. Web scraping depends on page structure, so the script may break if those sites change.


