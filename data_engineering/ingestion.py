"""
 Data ingestion module for importing Chess.com API data into a pandas DataFrame
 obeying DE principles and best practices such as modularity, reusability, idempotency, and maintainability.
 Not sure how far I'll take this, looking to have some fun with it and learn some new things along the way!
"""
# Import necessary libraries

import pandas as pd
import numpy as np
import requests 
from dotenv import load_dotenv, find_dotenv
import json
import os
import re
import sys
import logging

find_dotenv() # Load environment variables from .env file, this is in .gitignore to avoid exposing sensitive information like API keys or credentials in version control.
load_dotenv() # Load environment variables from .env file, this is in .gitignore to avoid exposing sensitive information like API keys or credentials in version control.



def require(name: str) -> str:
    value = os.getenv(name) 
    if value is None:
        raise ValueError(f"Environment variable '{name}' is not set.")
    return value

