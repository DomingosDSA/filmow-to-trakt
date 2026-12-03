import re
from bs4 import BeautifulSoup
import movie
import json
import httpx
import unicodedata
import os
from dotenv import load_dotenv

load_dotenv()

USERNAME = os.getenv("USERNAME")

CURRENT_PAGE_HELPER = '?pagina='
FILMOW_URL   = "https://filmow.com"
CLIENT_UTILS = httpx.Client(
    headers={
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/138.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "pt,en;q=0.9",
    },
    follow_redirects=True,
    timeout=None
)    

# Get the movie's release year
def filmow_get_year(soup):
    line = soup.find('span', class_='movie__year')
    year = line.find("i").get_text(strip=True).strip("()")
 
    return year

# Gets the title bellow the main title (usually its in english)
def filmow_get_original_title(soup):
    line = soup.find('span', class_='mb-2')
    title = line.find("i").get_text(strip=True)
    
    return title

# If the search fails by using the 'en' title, the script tries to use alternative titles if theres any
def filmow_get_alternative_titles(soup):
    titles = []
    
    if (soup is None):
        return None
  
    alt_titles = soup.find('ul', class_='list-unstyled mb-0')
    
    if (alt_titles is None):
        return None

    for li in alt_titles.find_all("li"):
        strong = li.find("strong")
        em = li.find("em")
        titles.append((strong.get_text(strip=True), em.get_text(strip=True)))

    return titles

# Converts the rating system from "1 - 5" to "1 - 10"

def convert_rating(rating):
    return int(float(rating) * 2)

# Get the user rate for the movies in the current page
# If movie has no user rating, adds None
def filmow_get_ratings(soup):
    ratings = []
    
    if (soup is None):
        return None
    
    stars = soup.find_all('div', class_='user-rating')

    if(stars is None):
        return None
    
    for rating in stars:
        span = rating.find('span', title=True)

        if span:
            match = re.search(r"\d+(?:\.\d+)?", span.get('title'))
            ratings.append(convert_rating(match.group()))
        else:
            ratings.append(None)

    return ratings

# Gets all movie's urls in the current page so we can access the movie's page and find the original title and year.
# Due to how the page is coded we get the urls doubled so we iterate skipping one of them (i = 0 -> 2 -> 4 and so on)
def filmow_get_movies_urls(soup):
    movies_url = []

    if (soup is None):
        return None

    movies = soup.find_all('a', class_="cover tip-movie")

    if (movies is None):
        return None

    for i in range(0, len(movies), 2):
        movies_url.append(filmow_get_movie_url(movies[i]))
    
    return movies_url

# Gets the url for a single movie. Helper for get_movies_url() function
def filmow_get_movie_url(movie):
    return f"{FILMOW_URL}{movie.get('href')}"

# Gets the portuguese title
def filmow_get_main_title(soup):
    line = soup.find('span', class_='movie__title')
    title = line.get_text(strip=True)
    
    return title

# Extract the movies one page at time
def extract_movies(soup):
    if (soup is None):
        return None

    movie_list = []
    ratings = filmow_get_ratings(soup)
    movies_urls = filmow_get_movies_urls(soup)
    
    for i in range(len(movies_urls)):
        movie_soup, response = get_soup(movies_urls[i])

        movie_title_pt = filmow_get_main_title(movie_soup)
        movie_title = filmow_get_original_title(movie_soup)
        movie_year = filmow_get_year(movie_soup)
        movie_rating = ratings[i]
        movie_alt_titles = filmow_get_alternative_titles(movie_soup)
        movie_url = movies_urls[i]
        
        movie_list.append(movie.Movie(title_pt=movie_title_pt,title_en=movie_title, year=movie_year, alt_titles=movie_alt_titles, user_rating=movie_rating , filmow_url=movie_url))

    return movie_list

# create the json file
def create_json(movie_list):
    return json.dumps(movie_list, default=lambda x: x.__dict__, indent=4, ensure_ascii=False)

#Try to find the imdbid from the tvdb page since imdb api is complicated to access
def tvdb_get_imdbid(soup):
    if (soup is None):
        return None

    for li in soup.find_all("li", class_="list-group-item"):
        if (li == None):
            return None

        strong = li.find("strong")

        if strong and strong.get_text(strip=True) == "On Other Sites":
            imdb_link = li.find("a", string="IMDB")

            if imdb_link:
                return imdb_link["href"].split('/')[4]

    return None

#rewrites the title so it can mimic the pattern for movie' pages on tvdb. e.g 'The Empty Man' turns into 'the-empty-man'
def format_movie_title(text):
    text = remove_accents(text).lower()
    text = remove_special_chars(text)
    text = replace_spaces(text)
    text = remove_extra_hifen(text)

    return text

# remove accents from the text. e.g 'à' turns into 'a'
def remove_accents(text):
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))

    return text

# Remove special chars like : / ! etc
def remove_special_chars(text):
    return re.sub(r"[^a-z0-9\s]", "", text)

# Replace spaces with - thats the default separator for the tvdb url for the movie name
def replace_spaces(text):
    return text.replace(' ', '-')

def remove_extra_hifen(text):
    return re.sub(r"-+", "-", text).strip("-")

# Returns the web page for given URL
def get_soup(url):
    response = CLIENT_UTILS.get(url)

    return BeautifulSoup(response.text, 'lxml'), response
