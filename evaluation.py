from tools.preprocess import stats
from tools.check_co_fire import cofire
from tools.check_fast_fire import fast_fire
from agent import run
import numpy as np
import pandas as pd
from collections import Counter
from google.genai import errors
import time

df = pd.read_csv('evaluation.csv')
summary_stats = stats(df).rename(columns={'alert_name': 'Alert', 'affected_service': "Service", 'fire_count': 'Times Fired', 'avg_resolution_time': 'Average Resolution Time (min)', 'most_common_action': 'Most Common Action', 'most_common_responder': 'Most Common Responding Team'})
patterns_cofire = cofire(df)
patterns_fast_fire = fast_fire(df)
consistency_tracker = {}
consistencies = []
results = {}
num_runs = 10

i = 0
while i < num_runs:
    try:
        report = run(summary_stats, patterns_fast_fire, patterns_cofire) # generate report
    except errors.ServerError as e:
        if e.code == 503:
            print(f'Server busy. Retrying in 5 seconds...')
            time.sleep(5)
            continue
        raise
    for a in report.alerts:
        key = (a.alert_name, a.service)
        if key in consistency_tracker:
            consistency_tracker[key].append(a.action)
        else:
            consistency_tracker[key] = [a.action]
    time.sleep(4)
    i += 1
    
print(consistency_tracker)
for key in consistency_tracker:
    recs = consistency_tracker[key]
    print(key, "\n")
    assert len(recs) == num_runs
    counts = Counter(recs)
    ele, count = counts.most_common(1)[0]
    results[key] = count / num_runs
    consistencies.append(count / num_runs)
consistencies_array = np.array(consistencies)
print("-----------Evaluation Report-----------\n")
print(f'Name of alert mock data: evaluation.csv')
print(f'Number of alerts in mock data: {len(df)}')
print(f'Mock alert data summary statistics:')
print(summary_stats)
print(f"Number of runs: {num_runs}")
print(f"% of alerts that received 100% consistent recommendations across runs: {np.sum(consistencies_array==1) / len(consistencies_array)}")
print(f"Average consistency across alerts: {np.mean(consistencies_array)}")
print(f'Alert with least consistency: {min(results, key=results.get)}')
print("---------------------------------------\n")

    
