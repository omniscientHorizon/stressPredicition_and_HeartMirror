import pandas as pd
from datetime import datetime
from collections import defaultdict

df_useful = pd.read_csv('apple_health_useful.csv')

daily_data = defaultdict(lambda: defaultdict(float))
counts = defaultdict(lambda: defaultdict(int))

for _, row in df_useful.iterrows():
    date_str = row['start_date']
    try:
        date = datetime.fromisoformat(date_str).date().isoformat()
    except:
        continue

    metric = row['type']
    value = row['value']
    try:
        value = float(value)
    except:
        continue

    if metric == 'HKQuantityTypeIdentifierHeartRateVariabilitySDNN':
        daily_data[date]['HRV'] += value
        counts[date]['HRV'] += 1
    elif metric == 'HKQuantityTypeIdentifierRestingHeartRate':
        daily_data[date]['RestingHR'] += value
        counts[date]['RestingHR'] += 1
    elif metric == 'HKQuantityTypeIdentifierStepCount':
        daily_data[date]['Steps'] += value
    elif metric == 'HKQuantityTypeIdentifierActiveEnergyBurned':
        daily_data[date]['Energy'] += value
    elif metric == 'HKCategoryTypeIdentifierSleepAnalysis':
        try:

            value = str(row['value'])
            if not any(v in value for v in [
                "Asleep", "HKCategoryValueSleepAnalysisAsleep",
                "HKCategoryValueSleepAnalysisAsleepCore",
                "HKCategoryValueSleepAnalysisAsleepDeep",
                "HKCategoryValueSleepAnalysisAsleepREM"
            ]):
                continue

            start = datetime.fromisoformat(row['start_date'])
            end = datetime.fromisoformat(row['end_date'])
            duration_hours = (end - start).total_seconds() / 3600

            if duration_hours < 0.25:
                continue

            daily_data[date]['Sleep'] += duration_hours
        except:
            continue


summary_rows = []
for date in sorted(daily_data.keys()):
    row = {'Date': date}
    for key, total in daily_data[date].items():
        if key in counts[date]:  
            row[key] = round(total / counts[date][key], 2)
        else:
            row[key] = round(total, 2)
    summary_rows.append(row)

df_summary = pd.DataFrame(summary_rows)
df_summary.to_csv('daily_summary.csv', index=False)
