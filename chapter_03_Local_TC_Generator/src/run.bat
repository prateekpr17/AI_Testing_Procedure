@echo off
cd /d "%~dp0"
echo Starting AI Azure DevOps Test Generator...
echo Open http://localhost:8501 in your browser when it says "You can now view your Streamlit app"
".venv\Scripts\streamlit.exe" run app.py
pause
