import numpy as np
from collections import deque

# Smooth angles with moving average
class AngleSmoother:
    def __init__(self, maxlen=5):
        self.buffer = deque(maxlen=maxlen)

    def smooth(self, value):
        self.buffer.append(value)
        return np.mean(self.buffer)

# Calculate joint angle between 3 points
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180.0 else angle