from copy import deepcopy

from pattern_rights.schedule_pipeline import schedule_cases


def scenario(name='normal'):
    return deepcopy(schedule_cases()[name])


def find(outcome, work_id):
    for section in ('arranged', 'held', 'frozen'):
        for row in outcome[section]:
            if row['work_id'] == work_id:
                return row
    raise KeyError(work_id)
