from .shared import STATES, generate_data, apply_state
PAGE_STATES=STATES['settings']
def generate_settings_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('settings',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
