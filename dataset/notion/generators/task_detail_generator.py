from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['task_detail']
def generate_task_detail_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('task_detail',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
