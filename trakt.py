import json
from datetime import datetime, timezone
import utils

def trakt_csv():
    movies_imdb_json = open(f'output/{utils.USERNAME}-movies-imdb.json', 'r', encoding='utf-8')
    trakt_csv        = open(f'output/{utils.USERNAME}-trakt.csv'       , 'w', encoding='utf-8')
    trakt_csv.write('imdb_id,type,watched_at,watchlisted_at,rating,rated_at\n')

    movies = json.load(movies_imdb_json)

    date_formated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for movie in movies:
        if movie['imdb_id'] is not None:

            if movie['user_rating'] is not None:
                trakt_csv.write(f'{movie['imdb_id']},movie,{date_formated},,{movie['user_rating']},{date_formated}\n')
            else:
                trakt_csv.write(f'{movie['imdb_id']},movie,{date_formated},,,{date_formated}\n')

    movies_imdb_json.close()
    trakt_csv.close()
