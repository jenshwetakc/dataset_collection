from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['search']
def generate_search_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('search',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
