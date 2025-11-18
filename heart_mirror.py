import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from datetime import datetime

df = pd.read_csv('daily_summary.csv')

df.columns = df.columns.str.strip().str.lower()

required_cols = ['date', 'restinghr', 'hrv']
for col in required_cols:
    if col not in df.columns:
        raise ValueError(f"Missing column: '{col}' in CSV")

df['date'] = pd.to_datetime(df['date'], errors='coerce')
df = df.dropna(subset=['date', 'restinghr', 'hrv'])
df = df.sort_values('date')

df['hr_scaled'] = (df['restinghr'] - df['restinghr'].min()) / (df['restinghr'].max() - df['restinghr'].min()) + 0.5
df['hrv_scaled'] = (df['hrv'] - df['hrv'].min()) / (df['hrv'].max() - df['hrv'].min())
df['hrv_scaled'] = df['hrv_scaled'].clip(0, 1)

fig, ax = plt.subplots(figsize=(5, 5))
ax.set_xlim(-2, 2)
ax.set_ylim(-2, 2)
ax.axis('off')

heart_patch = plt.Polygon(np.zeros((1, 2)), closed=True, color='red', alpha=0.8)
ax.add_patch(heart_patch)
date_text = ax.text(0, -1.8, '', ha='center', fontsize=12)

def heart_shape(size):
    t = np.linspace(0, 2 * np.pi, 100)
    x = size * 16 * np.sin(t)**3
    y = size * (13*np.cos(t) - 5*np.cos(2*t) - 2*np.cos(3*t) - np.cos(4*t))
    return np.column_stack([x / 20, y / 20])

def animate(i):
    hr = df.iloc[i]['hr_scaled']
    hrv = df.iloc[i]['hrv_scaled']
    size = 0.8 + 0.3 * hr + 0.2 * hrv
    shape = heart_shape(size)
    heart_patch.set_xy(shape)
    heart_patch.set_alpha(0.6 + 0.4 * hrv)
    date_text.set_text(df.iloc[i]['date'].strftime('%b %d, %Y'))
    return heart_patch, date_text

ani = animation.FuncAnimation(fig, animate, frames=len(df), interval=500, blit=True)

ani.save('heart_mirror.gif', writer='pillow', fps=2)


