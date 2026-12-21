import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
B = "Qwen/Qwen2.5-1.5B-Instruct"
m = AutoModelForCausalLM.from_pretrained(B, torch_dtype=torch.float16, low_cpu_mem_usage=True)
m = PeftModel.from_pretrained(m, "adapter").merge_and_unload()
m.save_pretrained("merged", safe_serialization=True)
AutoTokenizer.from_pretrained(B).save_pretrained("merged")
print("ok")
