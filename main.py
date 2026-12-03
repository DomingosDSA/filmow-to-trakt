import filmow_extractor
import trakt
import imdb
import sys
import time

def main():
    start = time.time()

    print(">>>>> Starting extracting movies...")
    movies = filmow_extractor.filmow_extractor()
    
    print("\n>>>>> Searching IMDB IDs...\n")
    found, not_found = imdb.find_imdbids()

    print("\n>>>>> Creating trakt.csv file")
    trakt.trakt_csv()

    print(">>>>>> Finished processing. trakt.csv created!")
    print(f"\nJob Done! {movies} movies were processed in {(time.time() - start) / 60:.2f} minutes!")
    print(f"Movies found: {found}.")
    print(f"Movies not found: {not_found}. Check the '[USER]-not-found.txt' file!")

#------------------------------------------------------------#

if __name__ == "__main__":
    sys.exit(main())
