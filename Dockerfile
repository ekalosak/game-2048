FROM miniconda

COPY conda.lock
RUN conda install --lock
