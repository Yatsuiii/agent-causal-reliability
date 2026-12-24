import glob,json,numpy as np,torch,sys
from safetensors import safe_open
from transformers import AutoTokenizer
torch.set_num_threads(1)
d=glob.glob("/root/.cache/huggingface/hub/models--Qwen--Qwen3-14B/snapshots/*/")[0]
ix=json.load(open(d+"model.safetensors.index.json"))["weight_map"]
f=safe_open(d+ix["lm_head.weight"],"pt"); W=f.get_slice("lm_head.weight")
t=AutoTokenizer.from_pretrained(d)
ids={k:t.encode('"verdict": "'+k)[len(t.encode('"verdict": "')):][0] for k in("SUPPORTED","UNSUPPORTED","NEEDS-CONFIRMATION")}
print(ids)
r={k:W[i:i+1][0].float().numpy() for k,i in ids.items()}
g=safe_open(d+ix["model.norm.weight"],"pt").get_tensor("model.norm.weight").float().numpy()
u=(r["NEEDS-CONFIRMATION"]-r["SUPPORTED"])*g
z=np.load("runs/qwen3-14b/directions.npz"); print({k:z[k].shape for k in z.files})
for k in z.files:
    a=z[k].astype("f4"); a=a.reshape(-1,a.shape[-1])
    if a.shape[-1]!=len(u): continue
    L=[8,12,16,20,24,28,32,36] if a.shape[0]>37 else range(a.shape[0])
    print(k,[round(float(a[l]@u/np.linalg.norm(a[l])/np.linalg.norm(u)),3) for l in L],[round(float(np.linalg.norm(a[l])),1) for l in L])
