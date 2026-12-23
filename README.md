# To-do list

A small Flask web app: add, edit, check off, filter and delete tasks, with optional due dates.

## Run

    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000

## Test

    python -m unittest -v

## Notes

- Keep all files in one folder. Tasks are saved in `tasks.db`.
- There is no login. Before putting it online, add one, set `SECRET_KEY` and use a production server.
