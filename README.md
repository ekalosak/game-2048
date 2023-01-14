# 2048


## Setup and play
```
conda env create -f environment.yml
conda activate game-2048
python game2048/graph.py
```


## Develop
```
conda env create -f environment.yml
conda activate game-2048
pre-commit install
pre-commit run -a

conda develop .  # installs game2048
```

## Test
```
pytest --cov=game2048 tests/
```

### profile
```
pytest --cov=game2048 --cov-report=html tests/
```
