from bs4 import BeautifulSoup
import httpx
import time
import traceback
import utils
import movie
import trakt
import imdb

USER_URL = f"https://filmow.com/usuario/{utils.USERNAME}/filmes/ja-vi/"

def filmow_extractor():
    movie_json     = open(f'output/{utils.USERNAME}-movies.json', 'w', encoding='utf-8')
    movie_csv_full = open(f'output/{utils.USERNAME}-movies.csv',  'w', encoding='utf-8')
    movie_csv_full.write('title_pt,title_en,year,alt_titles,user_rating,filmow_url,imdb_id\n')
    
    complete_movie_list = []
    page_count = 1
    current_page = USER_URL
    start = time.time()

    while True:
        print(f'Processing page [{page_count}]...')

        soup, response = utils.get_soup(current_page)

        if not response.status_code == 200:
            if response.status_code == 404:
                print(f'Finished processing pages! Ending with {response.status_code} at page {page_count}!')
                break

            print(f'ERROR! ABORTED WITH RESPONSE CODE {response.status_code} AT PAGE {page_count}!')
            break

        page_movie_list = utils.extract_movies(soup)
        for movie_data in page_movie_list:
            movie_csv_full.write(f'{movie_data.title_pt},{movie_data.title_en},{movie_data.year},{movie_data.alt_titles},{movie_data.user_rating},{movie_data.filmow_url},{movie_data.imdb_id}\n')
            complete_movie_list.append(movie_data)

        page_count += 1
        current_page = f'{USER_URL}{utils.CURRENT_PAGE_HELPER}{page_count}'
        # time.sleep(3) # Uncomment this if you are facing timeouts.  
          
    movie_json.write(utils.create_json(complete_movie_list))
    movie_json.close()
    movie_csv_full.close()

    return len(complete_movie_list)
