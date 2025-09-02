#!/bin/bash
# /home/marisu/Programming/wallpaper/setWallpaper.sh
gdbus monitor -y -d org.freedesktop.login1 | grep --line-buffered LockedHint |
	while read x; do
		case "$x" in 
			*"true"*)  echo "screen locked" & ;;
			*"false"*) /home/marisu/Programming/wallpaper/setWallpaper.sh  & ;;  
    		esac
  	done
