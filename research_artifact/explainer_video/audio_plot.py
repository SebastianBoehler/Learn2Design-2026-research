import json, numpy as np, soundfile as sf, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyloudnorm as pyln
R = json.load(open('audio/mix-report.json'))
mix, sr = sf.read('audio/mix.wav'); vo, _ = sf.read('audio/stem-voice.wav'); mu, _ = sf.read('audio/stem-music-ducked.wav')
t = np.arange(len(mix)) / sr
plt.rcParams.update({'font.family': 'IBM Plex Mono', 'font.size': 9, 'axes.facecolor': '#0E0E0C', 'figure.facecolor': '#0E0E0C',
                     'text.color': '#ECE6D8', 'axes.labelcolor': '#ECE6D8', 'xtick.color': '#8C887E', 'ytick.color': '#8C887E', 'axes.edgecolor': '#3A3934'})
fig, ax = plt.subplots(5, 1, figsize=(20, 13), sharex=True, gridspec_kw=dict(height_ratios=[1, 1, 1, 1.6, 1]))
def env(x, ms=20):
    b = int(sr * ms / 1000); n = len(x) // b * b
    a = np.abs(x[:n]).reshape(-1, b).max(1); return np.arange(len(a)) * b / sr, a
for a, x, col, name in [(ax[0], vo[:, 0], '#ECE6D8', 'VOICE (Kokoro af_heart)'), (ax[1], mu[:, 0], '#8C887E', 'MUSIC (ducked)'), (ax[2], mix[:, 0], '#FF5A26', 'MIX')]:
    tt, e = env(x); a.fill_between(tt, -e, e, color=col, lw=0); a.set_ylabel(name, rotation=0, ha='right', va='center'); a.set_ylim(-1, 1)
for c in R['cues']:
    ax[0].axvspan(c['t_start'], c['t_end'], color='#ECE6D8', alpha=0.08)
    ax[0].text(c['t_start'], 0.85, f"{c['i']:02d}", color='#ECE6D8', fontsize=8)
f, tt_, S = None, None, None
from scipy.signal import spectrogram
f, tt_, S = spectrogram(mix[:, 0], sr, nperseg=2048, noverlap=1536)
k = f <= 8000
ax[3].pcolormesh(tt_, f[k], 10 * np.log10(S[k] + 1e-12), shading='auto', cmap='magma', vmin=-110, vmax=-40)
ax[3].set_ylabel('SPECTROGRAM\n0-8 kHz', rotation=0, ha='right', va='center')
meter = pyln.Meter(sr, block_size=3.0)
st = []; ts = np.arange(3.0, t[-1], 0.5)
for x in ts:
    seg = mix[int((x - 3) * sr): int(x * sr)]
    st.append(meter.integrated_loudness(seg) if np.abs(seg).max() > 1e-4 else -70)
ax[4].plot(ts, st, color='#ECE6D8'); ax[4].axhline(-15, color='#FF5A26', ls='--', lw=1); ax[4].axhline(-19, color='#8C887E', ls=':', lw=1)
ax[4].set_ylim(-40, -8); ax[4].set_ylabel('SHORT-TERM\nLUFS (3 s)', rotation=0, ha='right', va='center')
ax[4].text(0.5, -14.3, 'target mix -15', color='#FF5A26'); ax[4].text(0.5, -18.3, 'music bed -19', color='#8C887E')
for a in ax:
    for c in R['cuts']:
        a.axvline(c['t'], color='#ECE6D8', lw=0.8, alpha=0.6)
    for tk in R['ticks']:
        a.axvline(tk['t'], color='#FF5A26', lw=1, ls=':')
for c in R['cuts']:
    ax[0].text(c['t'] + 0.15, 1.08, c['beat'].upper(), color='#ECE6D8', fontsize=9, transform=ax[0].get_xaxis_transform())
ax[4].set_xlabel('seconds  ·  white lines = cuts (on the 60 BPM grid)  ·  orange dotted = number ticks (+0.447 / −0.569 / gap 1.02)')
ax[4].set_xlim(0, R['total_s'])
fig.suptitle(f"Learn2Design explainer — audio review   mix {R['lufs_mix']} LUFS · voice {R['lufs_voice']} · music pre-duck {R['lufs_music_preduck']} / ducked {R['lufs_music_ducked']} · TP {R['true_peak_dbtp']} dBTP", color='#ECE6D8', y=0.995)
plt.tight_layout()
plt.savefig('out/audio-review-waveform.png', dpi=90)
print('out/audio-review-waveform.png')
