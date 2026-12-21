import os
import sys
from types import ModuleType
import torch

# Windows and Triton workarounds for custom architectures (e.g. PhoGPT)
os.environ["HF_HUB_DISABLE_SYMLINKS"] = "1"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

if "triton_pre_mlir" not in sys.modules:
    sys.modules["triton_pre_mlir"] = ModuleType("triton_pre_mlir")
if "triton" not in sys.modules:
    sys.modules["triton"] = ModuleType("triton")

# Signature-agnostic RoPE compatibility layer to support older custom models (e.g. PhoGPT/MPT) 
# alongside newer standard Llama models in recent transformers versions
class HFRotaryEmbeddingCompatibility(torch.nn.Module):
    def __init__(self, *args, **kwargs):
        super().__init__()
        if len(args) > 0 and isinstance(args[0], int):
            # Old signature: (dim, max_position_embeddings=2048, base=10000, device=None, scaling_factor=1.0)
            dim = args[0]
            max_position_embeddings = kwargs.get("max_position_embeddings", 2048)
            base = kwargs.get("base", 10000)
            scaling_factor = kwargs.get("scaling_factor", 1.0)
        else:
            # New signature: (config, device=None)
            config = args[0] if len(args) > 0 else kwargs.get("config")
            dim = getattr(config, "hidden_size", 4096) // getattr(config, "num_attention_heads", 32)
            max_position_embeddings = getattr(config, "max_position_embeddings", 2048)
            base = getattr(config, "rope_theta", 10000)
            rope_scaling = getattr(config, "rope_scaling", None)
            scaling_factor = 1.0
            if isinstance(rope_scaling, dict):
                scaling_factor = rope_scaling.get("factor", 1.0)

        self.dim = dim
        self.max_position_embeddings = max_position_embeddings
        self.base = base
        self.scaling_factor = scaling_factor
        inv_freq = 1.0 / (base ** (torch.arange(0, dim, 2).float() / dim))
        self.register_buffer("inv_freq", inv_freq, persistent=False)
        self.max_seq_len_cached = max_position_embeddings
        t = torch.arange(self.max_seq_len_cached, dtype=inv_freq.dtype)
        t = t / scaling_factor
        freqs = torch.outer(t, inv_freq)
        emb = torch.cat((freqs, freqs), dim=-1)
        self.register_buffer("cos_cached", emb.cos(), persistent=False)
        self.register_buffer("sin_cached", emb.sin(), persistent=False)

    def forward(self, x, seq_len=None):
        return self.cos_cached[:seq_len].to(dtype=x.dtype), self.sin_cached[:seq_len].to(dtype=x.dtype)

try:
    import transformers.models.llama.modeling_llama as m
    m.LlamaRotaryEmbedding = HFRotaryEmbeddingCompatibility
    m.LlamaLinearScalingRotaryEmbedding = HFRotaryEmbeddingCompatibility
    m.LlamaDynamicNTKScalingRotaryEmbedding = HFRotaryEmbeddingCompatibility
except Exception:
    pass

# Patch PreTrainedModel for transformers v5.0+ compatibility (handles 'all_tied_weights_keys' attribute error)
from transformers import PreTrainedModel

def get_keys(self):
    if not hasattr(self, "_keys_val"):
        try:
            self._keys_val = self.get_expanded_tied_weights_keys(all_submodels=False)
        except Exception:
            self._keys_val = {}
    return self._keys_val

def set_keys(self, val):
    self._keys_val = val

PreTrainedModel.all_tied_weights_keys = property(get_keys, set_keys)

from .detector import DetectLLM

__all__ = ["DetectLLM"]
