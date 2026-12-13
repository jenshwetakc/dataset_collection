from .shared import STATES, generate_data, apply_state
PAGE_STATES=STATES['classes']
def generate_classes_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('classes',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
