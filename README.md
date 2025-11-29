# dataCycle

## Installation (Python 3.10+)

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
python -m pip install --upgrade pip
cp -n .env.example .env
```

## Web App

```bash
python main.py
open http://127.0.0.1:8050/
```

![dataCycle screenshot](assets/img/screenshot.png)

## Zip

```bash
zip -r datacycle.zip \
  assets/ src/ tests/ \
  .env.example \
  .gitignore \
  eda.ipynb main.py \
  README.md \
  requirements.txt requirements-dev.txt \
  -x "*/__pycache__/*"
```

```bash
unzip datacycle.zip -d datacycle
```
