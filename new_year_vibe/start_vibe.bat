@echo off
chcp 65001 > nul
echo Установка нужных библиотек...
pip install PyQt6 pywin32
echo Запуск новогоднего вайба!
start "" pythonw new_year_vibe.py
