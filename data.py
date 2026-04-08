"""Generates mock alert data for the past week."""
import random
from datetime import datetime, timedelta
import pandas as pd

services = [
    "login",
    "profile",
    "rewards",
    "session management",
    "sign in UI",
    "personalization",
    "order management",
    "profile UI",
    "user communications",
    "loyalty UI",
]

correlations = {'login': 'sign in UI', 'profile': 'profile UI', 'rewards': 'loyalty UI', 'session management': 'profile UI', 'sign in UI': 'login', 'personalization': 'profile UI', 'order management': 'profile UI', 'profile UI': 'profile', 'user communications': 'sign in UI', 'loyalty UI': 'rewards'}

alerts = [
    "95th percentile latency",
    "excessive 5xx",
    "excessive 4xx",
    "traffic threshold exceeded",
    "99th percentile latency",
]

responders = ["ops offshore", "ops", "account RE", "db RE"]

alert_types = {
    "noisy_auto": {"fire_rate": "high", "resolve_time": 5, 'action_taken': 'auto_resolved'},
    "noisy": {"fire_rate": "high", "resolve_time": 45, 'action_taken': 'investigated'},
    "real": {"fire_rate": "low", "resolve_time": 25, 'action_taken': 'escalated'},
    "correlated": {"fire_rate": "med", "resolve_time": 20, 'action_taken': 'investigated'},
    "nighttime": {"fire_rate": "low", "resolve_time": 60, 'action_taken': 'monitored'},
}

csv_cols = [
    "alert_name",
    "affected_service",
    "fire_time",
    "resolved_time",
    "responder",
    "action_taken",
]
def generate_alert(service, alert, first_fire, resolve_delta, responder, action, count):
    service_list = []
    alert_list = []
    fired_times_list = []
    resolved_times_list = []
    responders_list = []
    actions_list = []
    fire = first_fire
    for i in range(count):
        service_list.append(service)
        alert_list.append(alert)
        fired_times_list.append(fire)
        resolved_times_list.append(fire + timedelta(minutes=resolve_delta))
        responders_list.append(responder)
        actions_list.append(action)
        fire = fire + timedelta(minutes=2)
    return alert_list, service_list, fired_times_list, resolved_times_list, responders_list, actions_list
    
def generate_data():
    random.seed(42)
    all_alerts = []
    all_services = []
    all_fires = []
    all_resolved = []
    all_responders = []
    all_actions = []
    start = datetime.now()
    for i in range(1000):
        service = random.choice(services)
        print(service)
        alert = random.choice(alerts)
        responder = random.choice(responders)
        alert_category = random.choice(list(alert_types.keys()))
        fire_rate = alert_types[alert_category]['fire_rate']
        resolve_delta = alert_types[alert_category]['resolve_time']
        action = alert_types[alert_category]['action_taken']
        fire = start
        if fire_rate == 'high':
            count = 5
        elif fire_rate == 'med':
            count = 2
        else:
            count = 1
        alert_list, services_list, fired_times_list, resolved_times_list, responders_list, actions_list = generate_alert(service, alert, fire, resolve_delta, responder, action, count)
        if alert_category == 'correlated':
            corr_service = correlations[service]
            fire = fire + timedelta(minutes=1)
            corr_alert_list, corr_services_list, corr_fired_times_list, corr_resolved_times_list, corr_responders_list, corr_actions_list = generate_alert(corr_service, alert, fire, resolve_delta, responder, action, count)
            # alert_list, services_list, fired_times_list, resolved_times_list, responders_list, actions_list += corr_alert_list, corr_services_list, corr_fired_times_list, corr_resolved_times_list, corr_responders_list, corr_actions_list
            alert_list += corr_alert_list
            services_list += corr_services_list
            fired_times_list += corr_fired_times_list 
            resolved_times_list += corr_resolved_times_list
            responders_list += corr_responders_list
            actions_list += corr_actions_list
        all_alerts.extend(alert_list)
        all_services.extend(services_list)
        all_fires.extend(fired_times_list)
        all_resolved.extend(resolved_times_list)
        all_responders.extend(responders_list)
        all_actions.extend(actions_list)
        start = start + timedelta(hours=4)
    df = pd.DataFrame({"alert_name": all_alerts, "affected_service": all_services, "fire_time": all_fires, "resolved_time": all_resolved, "responder": all_responders, "action_taken": all_actions})
    df.to_csv('sample_data.csv')
    return df

if __name__ == '__main__':
    generate_data()
        