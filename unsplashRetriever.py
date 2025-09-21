import os
import time
import requests
import argparse

import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime as dt

__saveDir    = Path("~/Programming/wallpaper/downloads").expanduser()
__sourceCSV  = Path("~/Programming/wallpaper/downloads/source.csv").expanduser()
__workingDir = Path(f"~/Programming/wallpaper").expanduser()
load_dotenv(__workingDir / "keys.env")
__header = {
    "Authorization": f"Client-ID {os.getenv('UNSPLASH_ACCESS_KEY')}"
}
__goodDims = [(3840, 2160), (2560, 1440), (1920, 1080)]

def retrieveRandom(saveDir: Path | str = __saveDir, params: dict[str, str] = {}, forceRefetch: bool = False) -> None:
    """
    The only supported parameters for this function are:
    - collections: public collection ID(‘s) to filter selection. If multiple, comma-separated
    - topic: public topic ID(‘s) to filter selection. If multiple, comma-separated
    - username: limit selection to a single user
    - query: limit selection to photos matching a search term
    - orientation: valid values = landscape / portrait / squarish [no effect as it's hard-coded to be landscape in code]
    - content_filter: high / low; default = low
    - count: the number of photos to retrieve, default = 1 [no effect as it's hard-coded to be 1 in code]
    """
    assert isinstance(saveDir, (Path, str)), "saveDir must be a Path or string."
    assert isinstance(params, dict), "params must be a dictionary."
    __paramsWithOrientation = {}
    for key in params.keys():
        if key in [
            "collections", "topic", "username", "query", "orientation", "content_filter", "count"
        ]:
            __paramsWithOrientation[key] = params[key]
        else:
            print(f"Ignoring invalid parameter {{{key}: {params[key]}}}")

    __paramsWithOrientation = {**params, "orientation": "landscape", "count": 1}
    savePath = Path(saveDir) / f"img{dt.now().date().strftime('%d-%m-%y')}.jpg"

    if savePath.exists() and not forceRefetch:
        print(f"Image already exists at {savePath}. Use forceRefresh=True to overwrite.")
        return

    connectionTimeout = 5  # seconds
    while True:
        try:
            response = requests.get(
                "https://api.unsplash.com/photos/random", 
                headers = __header, 
                params = __paramsWithOrientation
            )
            break
        
        # except no internet connection
        except requests.exceptions.ConnectionError:
            print(f"No internet connection. Retrying in {connectionTimeout} seconds...")
            time.sleep(max(30, connectionTimeout))
            connectionTimeout += 5

        # except any other request exception
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}. Retrying in {connectionTimeout} seconds...")
            time.sleep(max(30, connectionTimeout))
            connectionTimeout += 5
        
    assert response.status_code == 200, "Failed to retrieve image metadata."

    width = None
    height = None
    for w, h in __goodDims:
        if width is None or (response.json()['width'] >= w and response.json()['height'] >= h):
            width = w
            height = h
            break

    assert width is not None and height is not None, "No suitable dimensions found."

    source     = response.json()['links']['html']
    cropImgURL = response.json()['urls']['raw'] + f"&w={width}&h={height}&fit=crop&crop=center&q=100"
    cropImg    = requests.get(cropImgURL)

    if __sourceCSV.exists():
        df = pd.read_csv(__sourceCSV, index_col = 'date', parse_dates = ['date'])
        
        # update today's date if it already exists
        if dt.now().date() in df.index:
            df.loc[dt.now().date(), 'source'] = source
            df.to_csv(__sourceCSV)
        # else, append new row
        else:
            df = pd.concat([df, pd.DataFrame([source], 
                                             columns = ['source'], 
                                             index = pd.Index([dt.now().date()], name = 'date'))])
            df.to_csv(__sourceCSV)

    else:
        df = pd.DataFrame([source], 
                          columns = ['source'], 
                          index = pd.Index([dt.now().date()], name = 'date'))
        df.to_csv(__sourceCSV)
    
    assert cropImg.status_code == 200, "Failed to retrieve image."
    try:
        with open(savePath, "wb") as f:
            f.write(cropImg.content)
        print(f"Image with resolution {width}x{height} saved to {savePath}.")

    except Exception as e:
        print(f"Error saving image: {e}")
    finally:
        cropImg.close()
        response.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description = "Unsplash Random Photo Retriever.")
    parser.add_argument("--force", "-f",       action = "store_true", help = "Force re-fetching the image even if it already exists.")
    parser.add_argument('--dir', '-d',         type = str, default = str(__saveDir), help = "Directory to save the image.")
    parser.add_argument('--collections', '-c', type = str, help = "Public collection ID(s) to filter selection. If multiple, comma-separated.")
    parser.add_argument('--topic', '-t',       type = str, help = "Public topic ID(s) to filter selection. If multiple, comma-separated.")
    parser.add_argument('--username', '-u',    type = str, help = "Limit selection to a single user.")
    parser.add_argument('--query', '-q',       type = str, help = "Limit selection to photos matching a search term.")
    parser.add_argument('--content_filter',    type = str, choices = ['low', 'high'], help = "Content filter level: high / low; default = low.")
    args = parser.parse_args()
    params = {
        "collections": args.collections,
        "topic": args.topic,
        "username": args.username,
        "query": args.query,
        "content_filter": args.content_filter
    }
    
    retrieveRandom(saveDir = args.dir, params = params, forceRefetch = args.force)