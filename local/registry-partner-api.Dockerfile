# The registry's Partner API with the DCI-shaped NRLAIS ingest. Built by setup_gen2.sh.
ARG BASE
FROM ${BASE}
ARG EXT=/usr/local/lib/python3.12/site-packages/openg2p_registry_farmer_extension
COPY ingestion_pipeline/nrlais_ingest.py ${EXT}/ingestion_pipeline/
COPY runtime.py ${EXT}/
RUN rm -r ${EXT}/nrlais
