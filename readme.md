Cinema Bot

Overview The bot uses Telegram API via aiogram and fetches movie or TV show data from The Movie Database (TMDB) with aiohttp. It builds a watch link to JustWatch search results, and stores per-user history and statistics in a local SQLite database.

Commands /start — greeting and usage /help — list of commands /history — recent search history for the current user /stats — how many times each title was shown to the current user

How It Works

Every text message is treated as a search query.
The bot calls TMDB search and picks the best match among movies and TV shows.
It fetches detailed data, formats title, rating, overview, and poster.
It sends the poster with a caption and a JustWatch search link.
It logs every query in SQLite and uses it for /history and /stats.

bot username: @filmfilmfilmcinema_bot