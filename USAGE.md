# Install
conda env create

# Activate
conda activate gtfe

# Update
Add package to environment.yml
conda env update --file environment.yml --prune

# Test
Ensure installation and activate env.
pip install -e .
pytest
