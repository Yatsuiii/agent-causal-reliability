#!/bin/bash
# Rebuild the corpus vault from current DBs (stage1 outputs must be removed to refit clusters)
cd /run/media/Yatsuiii/Windows-SSD/claude_scratch/lit_survey
V=/run/media/Yatsuiii/Windows-SSD/Users/lenovo/corpus-vault
python3 corpus_stage2.py && cd $V && rm -rf graphify-out && mkdir graphify-out && /home/Yatsuiii/.local/share/uv/tools/graphifyy/bin/python - <<'PY'
import json
from graphify.build import build_from_json
from graphify.cluster import cluster, score_all
from graphify.export import to_json, to_html, to_obsidian
G=build_from_json(json.load(open('build/extraction.json'))); comm=cluster(G); coh=score_all(G,comm)
labels={c:f"C{c} "+" / ".join(G.nodes[n].get('label','')[:30] for n in sorted(ns,key=lambda n:-G.degree(n))[:2]) for c,ns in comm.items()}
to_json(G,comm,'graphify-out/graph.json',community_labels=labels); to_html(G,comm,'graphify-out/graph.html',community_labels=labels); to_obsidian(G,comm,'graphify-out/obsidian-graph',community_labels=labels,cohesion=coh)
print(G.number_of_nodes(),G.number_of_edges(),len(comm))
PY
