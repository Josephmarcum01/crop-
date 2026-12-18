@echo off
title Hydro Studio Bridge
:loop
python "C:\Users\Computer 1\OneDrive\Desktop\Hydro Bridge\phc493_bridge1.py"
echo Bridge stopped. Restarting in 5 seconds...
timeout /t 5 /nobreak >nul
goto loop
