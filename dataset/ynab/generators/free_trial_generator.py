from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['free_trial']
def generate_free_trial_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('free_trial',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
