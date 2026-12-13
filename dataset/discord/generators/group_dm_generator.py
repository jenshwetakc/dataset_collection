from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['group_dm']
def generate_group_dm_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('group_dm',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
