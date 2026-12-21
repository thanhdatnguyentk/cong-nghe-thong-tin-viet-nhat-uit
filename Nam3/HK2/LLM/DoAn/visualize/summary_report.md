# DNA-DetectLLM Benchmark Summary Report

## 1. Overall Model Ranking

| Model           |   AUROC_Mean |   AUROC_Std |   AUROC_Min |   AUROC_Max |   F1_Mean |   F1_Std |
|:----------------|-------------:|------------:|------------:|------------:|----------:|---------:|
| Mistral-7B-v0.1 |       0.951  |      0.0287 |      0.8924 |      0.9883 |    0.8926 |   0.0369 |
| Falcon-7B       |       0.9453 |      0.0342 |      0.88   |      0.9885 |    0.8918 |   0.0335 |
| Llama-3-8B      |       0.9321 |      0.0539 |      0.8571 |      0.9942 |    0.8777 |   0.0732 |
| Llama-1-2-Mix   |       0.8057 |      0.1141 |      0.5894 |      0.9731 |    0.7775 |   0.0978 |
| Qwen2.5-7B      |       0.7238 |      0.1405 |      0.4954 |      0.9188 |    0.7217 |   0.1229 |
| Qwen2.5-1.5B    |       0.7198 |      0.1309 |      0.5103 |      0.923  |    0.7216 |   0.1223 |

## 2. Adversarial Robustness Analysis

Comparing performance on General datasets vs Adversarial Attack datasets.

| Model           |   Adversarial |   General |   Robustness_Gap |   Robustness_Ratio |
|:----------------|--------------:|----------:|-----------------:|-------------------:|
| Llama-3-8B      |      0.932728 |  0.890781 |       -0.0419469 |           1.04709  |
| Falcon-7B       |      0.943753 |  0.90768  |       -0.0360728 |           1.03974  |
| Mistral-7B-v0.1 |      0.950852 |  0.922025 |       -0.0288269 |           1.03126  |
| Llama-1-2-Mix   |      0.768619 |  0.835019 |        0.0663997 |           0.920481 |
| Qwen2.5-1.5B    |      0.6943   |  0.77023  |        0.0759293 |           0.90142  |
| Qwen2.5-7B      |      0.697482 |  0.780067 |        0.0825858 |           0.89413  |

## 3. Top Performer per Dataset

|    | Dataset               | Model           |    AUROC |   Best_F1 |
|---:|:----------------------|:----------------|---------:|----------:|
| 47 | Arxiv-Claude          | Llama-3-8B      | 0.994236 |  0.937269 |
| 25 | Arxiv-GPT4            | Falcon-7B       | 0.969614 |  0.850539 |
| 48 | Arxiv-Gemini          | Llama-3-8B      | 0.99162  |  0.9511   |
| 51 | Attack-Claude-delete  | Llama-3-8B      | 0.991751 |  0.964208 |
| 31 | Attack-Claude-dipper  | Falcon-7B       | 0.949191 |  0.89685  |
| 53 | Attack-Claude-insert  | Llama-3-8B      | 0.982966 |  0.944531 |
| 54 | Attack-Claude-replace | Llama-3-8B      | 0.980611 |  0.940578 |
| 38 | Attack-GPT4-delete    | Falcon-7B       | 0.943937 |  0.897366 |
| 81 | Attack-GPT4-dipper    | Mistral-7B-v0.1 | 0.967105 |  0.92779  |
| 40 | Attack-GPT4-insert    | Falcon-7B       | 0.906224 |  0.860444 |
| 41 | Attack-GPT4-replace   | Falcon-7B       | 0.901569 |  0.852613 |
| 55 | Attack-Gemini-delete  | Llama-3-8B      | 0.990557 |  0.980124 |
| 35 | Attack-Gemini-dipper  | Falcon-7B       | 0.966148 |  0.925589 |
| 57 | Attack-Gemini-insert  | Llama-3-8B      | 0.989578 |  0.974264 |
| 58 | Attack-Gemini-replace | Llama-3-8B      | 0.989288 |  0.97366  |
| 64 | DetectRL-Multidomain  | Mistral-7B-v0.1 | 0.892424 |  0.850358 |
| 65 | DetectRL-Multillm     | Mistral-7B-v0.1 | 0.931873 |  0.875756 |
| 21 | M4                    | Falcon-7B       | 0.916753 |  0.876623 |
| 66 | RealDet               | Mistral-7B-v0.1 | 0.95088  |  0.899702 |
| 49 | WP-GPT4               | Llama-3-8B      | 0.982531 |  0.886378 |
| 29 | Xsum-GPT4             | Falcon-7B       | 0.988513 |  0.918771 |

