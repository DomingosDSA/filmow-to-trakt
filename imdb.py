import httpx
from bs4 import BeautifulSoup
import json
import re
import unicodedata
import utils
import time

TVDB_URL = "https://www.thetvdb.com/movies/"

def find_imdbids():
    movies_json      = open(f'output/{utils.USERNAME}-movies.json',      'r', encoding='utf-8')
    log_not_found    = open(f'output/{utils.USERNAME}-not-found.txt',    'w', encoding='utf-8')
    movies_imdb_json = open(f'output/{utils.USERNAME}-movies-imdb.json', 'w', encoding='utf-8')

    movies = json.load(movies_json)
    
    found     = 0
    not_found = 0

    imdbid = None
    for movie in movies:
        formated_title = utils.format_movie_title(movie['title_en'])
        print("------------------------------------------------------------------------")
        print(f'Processing {movie['title_en']} ({movie['year']}) [{formated_title}]...')

        soup, response = utils.get_soup(f'{TVDB_URL}{formated_title}')
        imdbid = utils.tvdb_get_imdbid(soup)

        if (imdbid is None):
            alt_titles = movie['alt_titles']
            if (not alt_titles is None):
                alt_titles.append([movie['title_pt'], 'Brasil'])

            if (not alt_titles is None):
                for alt_title in alt_titles:
                    formated_title = utils.format_movie_title(alt_title[0])
                    print(f' ---- Main title not found. Trying alternative titles {[formated_title]}.')
                    soup, response = utils.get_soup(f'{TVDB_URL}{formated_title}')
                    imdbid = utils.tvdb_get_imdbid(soup)
                    time.sleep(1)
                    
                    if (not imdbid is None):
                        print(f' ++++ Found using alternative title {[formated_title]}')
                        break
        
        movie['imdb_id'] = imdbid
            
        if(imdbid is None):
            print(f'{movie['title_en']} ({movie['year']}) not found!')
            log_not_found.write(f'{movie['title_en']} ({movie['year']})\n')
            not_found += 1
        else:
            print("Found!")
            found += 1
        
        time.sleep(2)

    json.dump(movies, movies_imdb_json, ensure_ascii=False, indent=4)
    movies_imdb_json.close()
    movies_json.close()
    log_not_found.close()

    return found, not_found
