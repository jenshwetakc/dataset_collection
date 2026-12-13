from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['artifact_document']
def generate_artifact_document_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('artifact_document',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
