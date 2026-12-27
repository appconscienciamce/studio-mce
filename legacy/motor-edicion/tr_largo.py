import json, sys, time
from faster_whisper import WhisperModel
t=time.time()
m = WhisperModel(sys.argv[3] if len(sys.argv)>3 else "medium", device="cpu", compute_type="int8", cpu_threads=4)
segs,_ = m.transcribe(sys.argv[1], language="es", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
w=[]; out=[]
for s in segs:
    out.append(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}")
    w += [[x.word.strip(), round(x.start,2), round(x.end,2)] for x in s.words if x.word.strip()]
json.dump(w, open(sys.argv[2],"w",encoding="utf-8"), ensure_ascii=False)
print("\n".join(out)); print("seg", round(time.time()-t,1))
