"""
Testing PGN data parsing from Chess.com API response. I'm deriving a schema for the PGN data to be used in the ingestion.py module. This module is designed to test the functionality of the data ingestion module for importing Chess.com API data into a pandas DataFrame.
It ensures that the API requests are working correctly and that the data is being ingested properly.
"""

import requests
from dotenv import load_dotenv, find_dotenv
import pandas as pd#
import json
import os
from pathlib import Path

find_dotenv()

pd.set_option('display.max_columns', None) # Display all columns in the DataFrame

USERNAME = os.getenv("CHESS_USERNAME") # Uses require function to get Username from variable library
CONTACT_EMAIL = os.getenv("CHESS_CONTACT_EMAIL") # Same but for contact email

december_pgn = requests.get(f"https://api.chess.com/pub/player/{USERNAME}/games/2026/12", headers={"User-Agent": f"chess.com_api_project/0.1 (contact: {CONTACT_EMAIL})"}).json()
print(f"December PGN Response: {december_pgn}\n")

def json_to_pandas(json_data):
    """
    Convert JSON data to a pandas DataFrame.
    
    Parameters:
    json_data (dict): The JSON data to convert.
    
    Returns:
    pd.DataFrame: The resulting DataFrame.
    """
    # Check if 'games' key exists in the JSON data
    if 'games' not in json_data:
        raise ValueError("JSON data does not contain 'games' key.")
    
    # Normalize the JSON data to a flat table
    df = pd.json_normalize(json_data['games'])
    
    return df   

december_pgn_df = json_to_pandas(december_pgn)

# Save to CSV for schema inspection

december_pgn_df.to_csv(r"data_sets/december_pgn_data.csv", index=False) # In gitignore, so you can't see!

print(december_pgn_df.dtypes) # Check data types of the DataFrame columns
print(december_pgn_df.head()) # Display the first few rows of the DataFrame

# Removing unnecessary columns for schema derivation

columns_to_drop = ['url', 'uuid', 'white.uuid', 'black.uuid', 'white.@id', 'black.@id', 'rated', 'tcn']
december_pgn_df.drop(columns=columns_to_drop, inplace=True)

print(december_pgn_df.dtypes) # Check data types of the DataFrame columns

"""
Following steps need to be implemented:
- Derive a function to flatten the PGN data into a more usable format for analysis.
- Function for using initial board set up to describe type of game (e.g., standard, chess960, etc.)
- Function to name columns based on the CHESS_USERNAME instead of white vs black (could have a flag for user_colour?)
- Renaming columns for the user
"""

def chess_game_categorisation(initial_board_setup: str) -> str:
    """
    Categorize the chess game based on the initial board setup.
    
    Parameters:
    initial_board_setup (str): The initial board setup in FEN notation.
    
    Returns:
    str: The category of the chess game (e.g., 'Standard', 'Chess960', etc.).
    """
    # Example categorization logic based on FEN notation
    if initial_board_setup == "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1":
        return "Standard"
    elif initial_board_setup.startswith("rnbqkbnr") == True:
        return "Chess960"
    else:
        return "Other"

december_pgn_df['game_category'] = december_pgn_df['initial_setup'].apply(chess_game_categorisation)
december_pgn_df.drop(columns=['initial_setup'], inplace=True) # Drop the initial setup column after categorization

opening_types_prefix = 'https://www.chess.com/openings/' # To be removed from eco string

december_pgn_df['eco'] = december_pgn_df['eco'].str.replace(opening_types_prefix, '', regex=False).str.replace("-", " ", regex=False) # Remove the prefix from the eco column
december_pgn_df.rename(columns={'eco': 'opening_type'}, inplace=True) # Rename the eco column to opening_type
print(december_pgn_df.head())

print(december_pgn_df['pgn'][0])