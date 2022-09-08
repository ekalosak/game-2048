# 2048


## Setup and play
```
conda env create -f environment.yml
conda activate game-2048
python game2048/graph.py
```


## Dockerfile doesn't work

## Develop
```
conda env create -f environment.yml
conda activate game-2048
pre-commit install
pre-commit run -a
```

## Test
```
pytest --cov=game2048 tests/
```

### profile
```
pytest --cov=game2048 --cov-report=html tests/
```
