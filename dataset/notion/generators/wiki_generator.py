from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['wiki']
def generate_wiki_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('wiki',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
