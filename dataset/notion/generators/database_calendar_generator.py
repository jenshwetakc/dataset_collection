from .shared import STATES,generate_data,apply_state
PAGE_STATES=STATES['database_calendar']
def generate_database_calendar_data(sample_index=0,assets_dir=None,state=None):
 data=generate_data('database_calendar',sample_index,assets_dir)
 return apply_state(data,state or PAGE_STATES[0])
