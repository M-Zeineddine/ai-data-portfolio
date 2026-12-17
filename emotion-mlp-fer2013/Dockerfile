FROM apache/airflow:3.1.5-python3.12

ARG TORCH_INDEX=https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir torch --index-url ${TORCH_INDEX}
RUN pip install --no-cache-dir numpy matplotlib pillow scikit-learn kagglehub mlflow

COPY --chown=airflow:root dags /opt/airflow/project/dags
COPY --chown=airflow:root src /opt/airflow/project/src

ENV AIRFLOW__CORE__DAGS_FOLDER=/opt/airflow/project/dags \
    AIRFLOW__CORE__LOAD_EXAMPLES=False \
    FER_WORK_DIR=/opt/airflow/project/data \
    MLFLOW_TRACKING_URI=sqlite:////opt/airflow/project/mlruns/mlflow.db

CMD ["standalone"]
