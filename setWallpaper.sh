#!/bin/bash
workingDir="$HOME/Programming/wallpaper"
wallpaper="$workingDir/downloads/img$(date '+%d-%m-%y').jpg"

if [ ! -f $wallpaper ]; then
	echo -e "retrieving new random image...\n"
	
	eval "$(micromamba shell hook --shell zsh)"
	micromamba activate wallpaper
	python "$workingDir/unsplashRetriever.py"
fi

plasma-apply-wallpaperimage "$wallpaper" >/dev/null
echo "wallpaper set"
