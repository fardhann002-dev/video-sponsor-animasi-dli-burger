"""Extracts source frames. usage: src.py clip:from:to ...   -> ../vid/a7/src/<clip>/<frame>.jpg + ../vid/a7/t/<clip>.json (1080x1920; 3:4 clips stay 1440x1920)"""
import sys, os, json, subprocess, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = R + '/vid/a7'
for s in sys.argv[1:]:
    n, a, b = s.split(':'); a, b = float(a), float(b); v = f'{R}/vid/dl2/IMG_{n}.MOV'
    p = np.sort([float(q.strip(',')) for q in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.split() if q.strip(',')]); fps = float(1 / np.median(np.diff(p))); i0, i1 = max(0, int(a * fps)), min(len(p) - 1, int(b * fps) + 1)
    d = f'{O}/src/{n}'; os.makedirs(d, exist_ok=True); os.makedirs(O + '/t', exist_ok=True); json.dump(dict(fps=fps, n=len(p)), open(f'{O}/t/{n}.json', 'w'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-ss', '%.4f' % max(p[i0] - .012, 0), '-i', v, '-frames:v', str(i1 - i0 + 1), '-fps_mode', 'passthrough', '-vf', 'scale=-2:1920:flags=lanczos,setsar=1', '-q:v', '2', '-start_number', str(i0), f'{d}/%05d.jpg'], check=True); print(n, i0, i1, len(p), round(fps, 3), 'max gap', round(float(np.diff(p).max()), 3), flush=True)
