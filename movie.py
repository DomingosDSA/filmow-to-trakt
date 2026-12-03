class Movie:
    def __init__(self, title_pt, title_en, year, alt_titles, user_rating, filmow_url, imdb_id=None):
        self.title_pt = title_pt
        self.title_en = title_en
        self.year = year
        self.alt_titles = alt_titles
        self.user_rating = user_rating
        self.filmow_url = filmow_url
        self.imdb_id = imdb_id