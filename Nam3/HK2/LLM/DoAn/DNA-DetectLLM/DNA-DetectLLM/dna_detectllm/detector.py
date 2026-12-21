from typing import Union

import os
import numpy as np
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from .utils import assert_tokenizer_consistency
from .metrics import entropy, sum_perplexity

torch.set_grad_enabled(False)

huggingface_config = {
    "TOKEN": os.environ.get("HF_TOKEN", None)
}

detectllm_ACCURACY_THRESHOLD = 0.9015310749276843
detectllm_FPR_THRESHOLD = 0.8536432310785527

DEVICE_1 = "cuda:0" if torch.cuda.is_available() else "cpu"
DEVICE_2 = "cuda:0" if torch.cuda.device_count() > 1 else DEVICE_1

class DetectLLM(object):
    def __init__(self,
                 observer_name_or_path: str = "tiiuae/falcon-7b",
                 performer_name_or_path: str = "tiiuae/falcon-7b-instruct",
                 use_bfloat16: bool = False,  # Thay đổi thành False vì T4 GPU trên Colab KHÔNG hỗ trợ bfloat16
                 max_token_observed: int = 1024,
                 mode: str = "low-fpr",
                 ) -> None:
        assert_tokenizer_consistency(observer_name_or_path, performer_name_or_path)

        self.change_mode(mode)

        # Sử dụng torch.float16 thay vì bfloat16 vì T4 GPU tương thích tốt nhất với float16
        quantization_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True
        )
        
        token = huggingface_config["TOKEN"]

        print(f"Loading observer model: {observer_name_or_path}...")
        config_kwargs_obs = {}
        if "phogpt" in observer_name_or_path.lower() or "mpt" in observer_name_or_path.lower():
            from transformers import AutoConfig
            try:
                config = AutoConfig.from_pretrained(observer_name_or_path, trust_remote_code=True, token=token)
                if hasattr(config, "attn_config"):
                    config.attn_config["attn_impl"] = "torch"
                config_kwargs_obs["config"] = config
            except Exception as e:
                print(f"Warning: Failed to configure attention for {observer_name_or_path}: {e}")

        self.observer_model = AutoModelForCausalLM.from_pretrained(
            observer_name_or_path,
            device_map=DEVICE_1,  # Ép toàn bộ model vào GPU 0 để tránh lỗi .to() do thư viện accelerate phân mảnh bộ nhớ
            quantization_config=quantization_config,
            trust_remote_code=True,
            token=token,
            **config_kwargs_obs
        )
        
        print(f"Loading performer model: {performer_name_or_path}...")
        config_kwargs_perf = {}
        if "phogpt" in performer_name_or_path.lower() or "mpt" in performer_name_or_path.lower():
            from transformers import AutoConfig
            try:
                config = AutoConfig.from_pretrained(performer_name_or_path, trust_remote_code=True, token=token)
                if hasattr(config, "attn_config"):
                    config.attn_config["attn_impl"] = "torch"
                config_kwargs_perf["config"] = config
            except Exception as e:
                print(f"Warning: Failed to configure attention for {performer_name_or_path}: {e}")

        self.performer_model = AutoModelForCausalLM.from_pretrained(
            performer_name_or_path,
            device_map=DEVICE_1,  # Ép toàn bộ model vào GPU 0
            quantization_config=quantization_config,
            trust_remote_code=True,
            token=token,
            **config_kwargs_perf
        )
        
        self.observer_model.eval()
        self.performer_model.eval()

        print("Models loaded successfully.")
        self.tokenizer = AutoTokenizer.from_pretrained(observer_name_or_path, token=token, trust_remote_code=True)
        if not self.tokenizer.pad_token:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.max_token_observed = max_token_observed

    def change_mode(self, mode: str) -> None:
        if mode == "low-fpr":
            self.threshold = detectllm_FPR_THRESHOLD
        elif mode == "accuracy":
            self.threshold = detectllm_ACCURACY_THRESHOLD
        else:
            raise ValueError(f"Invalid mode: {mode}")

    def _tokenize(self, batch: list[str]) -> transformers.BatchEncoding:
        encodings = self.tokenizer(
            batch,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=self.max_token_observed,
            return_token_type_ids=False)
        return encodings

    @torch.inference_mode()
    def _get_logits(self, encodings: transformers.BatchEncoding) -> torch.Tensor:
        # Let accelerate handle device placement
        observer_logits = self.observer_model(**encodings.to(self.observer_model.device)).logits
        performer_logits = self.performer_model(**encodings.to(self.performer_model.device)).logits
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        return observer_logits, performer_logits

    def compute_score(self, input_text: Union[list[str], str]) -> Union[float, list[float]]:
        batch = [input_text] if isinstance(input_text, str) else input_text
        encodings = self._tokenize(batch)
        observer_logits, performer_logits = self._get_logits(encodings)

        ppl = sum_perplexity(encodings, performer_logits)
        x_ppl = entropy(observer_logits.to(DEVICE_1), performer_logits.to(DEVICE_1),
                        encodings.to(DEVICE_1), self.tokenizer.pad_token_id)

        detectllm_scores = ppl / (2 * x_ppl)
        return detectllm_scores.tolist()

    def predict(self, input_text: Union[list[str], str]) -> Union[list[str], str]:
        scores = self.compute_score(input_text)
        detectllm_scores = np.array(scores)
        pred = np.where(detectllm_scores < self.threshold,
                        "Most likely AI-generated",
                        "Most likely human-generated"
                        ).tolist()
        return pred

    def cleanup(self):
        if hasattr(self, 'observer_model') and self.observer_model is not None:
            del self.observer_model
            del self.performer_model
            self.observer_model = None
            self.performer_model = None
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
