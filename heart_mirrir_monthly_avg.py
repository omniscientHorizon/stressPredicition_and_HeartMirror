import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from datetime import datetime

df = pd.read_csv('daily_summary.csv')
df.columns = df.columns.str.strip().str.lower()

required_cols = ['date', 'restinghr', 'hrv']
if not all(col in df.columns for col in required_cols):
    raise ValueError(f"CSV must contain columns: {required_cols}")

df['date'] = pd.to_datetime(df['date'], errors='coerce')
df = df.dropna(subset=['date', 'restinghr', 'hrv'])
df = df.sort_values('date')

df['month'] = df['date'].dt.to_period('M')
monthly = df.groupby('month').agg({
    'restinghr': 'mean',
    'hrv': 'mean'
}).reset_index()
monthly['month_str'] = monthly['month'].dt.strftime('%b %Y')


monthly['hr_scaled'] = (monthly['restinghr'] - monthly['restinghr'].min()) / (monthly['restinghr'].max() - monthly['restinghr'].min()) + 0.5
monthly['hrv_scaled'] = (monthly['hrv'] - monthly['hrv'].min()) / (monthly['hrv'].max() - monthly['hrv'].min())
monthly['hrv_scaled'] = monthly['hrv_scaled'].clip(0, 1)


def heart_shape(size):
    t = np.linspace(0, 2 * np.pi, 100)
    x = size * 16 * np.sin(t)**3
    y = size * (13*np.cos(t) - 5*np.cos(2*t) - 2*np.cos(3*t) - np.cos(4*t))
    return np.column_stack([x / 20, y / 20])


fig, ax = plt.subplots(figsize=(5, 5))
ax.set_xlim(-2, 2)
ax.set_ylim(-2, 2)
ax.axis('off')

heart_patch = plt.Polygon(np.zeros((1, 2)), closed=True, color='red', alpha=0.8)
ax.add_patch(heart_patch)
label_text = ax.text(0, -1.8, '', ha='center', fontsize=14)


def animate(i):
    row = monthly.iloc[i]
    size = 0.8 + 0.3 * row['hr_scaled'] + 0.2 * row['hrv_scaled']
    shape = heart_shape(size)
    heart_patch.set_xy(shape)
    heart_patch.set_alpha(0.6 + 0.4 * row['hrv_scaled'])
    label_text.set_text(row['month_str'])
    return heart_patch, label_text


ani = animation.FuncAnimation(fig, animate, frames=len(monthly), interval=800, blit=True)
ani.save('heart_mirror_monthly.gif', writer='pillow', fps=1)

