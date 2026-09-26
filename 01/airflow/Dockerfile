FROM apache/airflow:3.3.0-python3.12

USER root

RUN mkdir -p /opt/airflow/requirements && chown -R airflow:root /opt/airflow/requirements

USER airflow

WORKDIR /opt/airflow

COPY --chown=airflow:root requirements.txt /opt/airflow/requirements/airflow-requirements.txt

RUN pip install --no-cache-dir -r requirements/airflow-requirements.txt
