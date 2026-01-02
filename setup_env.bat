@echo off
echo Creating virtual environment...
python -m venv venv
echo Activating virtual environment and installing requirements...
call venv\Scripts\activate
pip install -r requirements.txt
echo Generating dummy data...
python generate_data.py
echo Setup complete! To run the app:
echo venv\Scripts\streamlit run app.py
pause
