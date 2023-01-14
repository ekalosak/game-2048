# Install dependencies
conda env create

# Activate virtualenv
conda activate gtfe

# Use game2048
python -m game2048

# Update virtualenv
conda install <pkg> && \
  conda env export > environment.yml

# Test game2048
Ensure installation and activate env.
pip install -e .
pytest
