from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['voice_channel']
def generate_voice_channel_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('voice_channel',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
