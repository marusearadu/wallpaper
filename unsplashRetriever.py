import os
import time
import requests
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime as dt

__saveDir    = Path("~/Programming/wallpaper/downloads").expanduser()
__workingDir = Path(f"~/Programming/wallpaper").expanduser()
load_dotenv(__workingDir / "keys.env")
__header = {
    "Authorization": f"Client-ID {os.getenv('UNSPLASH_ACCESS_KEY')}"
}
__goodDims = [(3840, 2160), (2560, 1440), (1920, 1080)]

def retrieveRandom(saveDir: Path | str = __saveDir, params: dict[str, str] = {}) -> None:
    """
    The only supported parameters for this function are:
    - collections: public collection ID(‘s) to filter selection. If multiple, comma-separated
    - topic: public topic ID(‘s) to filter selection. If multiple, comma-separated
    - username: limit selection to a single user
    - query: limit selection to photos matching a search term
    - orientation: valid values = landscape / portrait / squarish [no effect as it's hard-coded to be landscape in code]
    - content_filter: high / low; default = low
    - count: the number of photos to retrieve, default = 1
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

    __paramsWithOrientation = {**params, "orientation": "landscape"}
    savePath = Path(saveDir) / f"img{dt.now().date().strftime('%d-%m-%y')}.jpg"
    fullSavePath = Path(saveDir) / f"full/{dt.now().date().strftime('%d-%m-%y')}.jpg"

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

    fullImgURL = response.json()['urls']['full']
    cropImgURL = response.json()['urls']['raw'] + f"&w={width}&h={height}&fit=crop&crop=center&q=100"
    fullImg    = requests.get(fullImgURL)
    cropImg    = requests.get(cropImgURL)

    assert cropImg.status_code == 200 and fullImg.status_code == 200, "Failed to retrieve image."
    try:
        with open(savePath, "wb") as f:
            f.write(cropImg.content)
        print(f"Image with resolution {width}x{height} saved to {savePath}.")

        with open(fullSavePath, "wb") as f:
            f.write(fullImg.content)
    except Exception as e:
        print(f"Error saving image: {e}")
    finally:
        cropImg.close()
        fullImg.close()
        response.close()


if __name__ == "__main__":
    retrieveRandom()