#!/usr/bin/env python3
"""创建提示音文件"""

import wave
import struct
import os

def create_beep(filename, duration=0.5, freq=800):
    """创建一个简单的蜂鸣声"""
    sample_rate = 44100
    num_samples = int(duration * sample_rate)

    wav_file = wave.open(filename, 'w')
    wav_file.setnchannels(1)  # 单声道
    wav_file.setsampwidth(2)  # 16位
    wav_file.setframerate(sample_rate)

    for i in range(num_samples):
        # 生成正弦波
        t = float(i) / sample_rate
        value = int(32767 * 0.5 * (1 + (i < num_samples * 0.8)))  # 简单的fade in/out
        sample = int(32767 * 0.3 * (1 if int(t * freq * 2) % 2 else -1))
        wav_file.writeframes(struct.pack('h', sample))

    wav_file.close()
    print(f"已创建: {filename}")

if __name__ == '__main__':
    assets_dir = 'assets'
    os.makedirs(assets_dir, exist_ok=True)

    # 创建提示音
    create_beep(f'{assets_dir}/notification.wav')

    print("\n提示音创建完成！")
