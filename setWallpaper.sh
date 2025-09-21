#!/bin/bash

if [ "$(whoami)" != "marisu" ]; then
  echo "This script must be run as marisu."
  exit 1
fi

cd "$HOME/Programming/wallpaper"
wallpaper="$PWD/downloads/img$(date '+%d-%m-%y').jpg"

if [ ! -f $wallpaper ]; then
	echo "Retrieving (new) random image..."
	
	eval "$(micromamba shell hook --shell zsh)"
	micromamba activate wallpaper
	python unsplashRetriever.py
	plasma-apply-wallpaperimage "$wallpaper" >/dev/null
	echo "Wallpaper set."

	# only keep the last 10 wallpapers in the directory
	ls -t downloads/img*.jpg | sed -e '1,10d' | xargs rm -f

fi
