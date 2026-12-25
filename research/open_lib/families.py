"""Layer-streamed runner for more model families than layerstream.Runner covers (kept apart so that the frozen file does not change).
Adds: an output head stored under a multimodal prefix (Ministral 3), Granite's embedding and logit multipliers.
Not covered (refused, not approximated): models with sliding-window or mixed layer types shorter than the prompts, such as Gemma and Olmo 3."""
import torch
from layerstream import Runner, share_prefixes  # noqa: F401
class FamRunner(Runner):
    def __init__(self, path, dtype=torch.bfloat16, threads=4):
        super().__init__(path, dtype, threads); c = self.cfg
        kinds = set(getattr(c, "layer_types", None) or ["full_attention"]); assert kinds == {"full_attention"}, kinds
        assert not getattr(c, "sliding_window", None) or not getattr(c, "use_sliding_window", True) or c.sliding_window > 8192, c.sliding_window
        hs = [k for k in self.where if k.endswith("lm_head.weight")]; assert len(hs) <= 1
        if hs: self.head = self._t(hs[0])
        else: assert getattr(c, "tie_word_embeddings", False) or c.model_type.startswith("ministral"), "no output head found"
        if getattr(c, "embedding_multiplier", None): self.embed = self.embed.clone() * c.embedding_multiplier
        if getattr(c, "logits_scaling", None): self.head = self.head / c.logits_scaling
