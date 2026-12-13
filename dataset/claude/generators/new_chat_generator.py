from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['new_chat']
def generate_new_chat_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('new_chat',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
