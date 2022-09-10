FROM miniconda

WORKDIR src
COPY conda.lock .
RUN conda install --lock
COPY game2048 tests .

CMD ["pytest"]
