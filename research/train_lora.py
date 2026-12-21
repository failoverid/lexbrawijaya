"""QLoRA untuk B5 pada generator kompak (default Qwen2.5-1.5B-Instruct, muat di GPU 6 GB).
BELUM DIJALANKAN di mesin ini: butuh `pip install torch transformers peft bitsandbytes datasets` dan unduh model HF.
Pakai: python train_lora.py [--model Qwen/Qwen2.5-1.5B-Instruct] [--epochs 2]
Keluaran: adapter/ (adapter LoRA) + adapter/train_log.json (loss per langkah). Seed dan hyperparameter dicatat di run_config.json."""
import argparse, json, os
import torch
from datasets import load_dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer, TrainingArguments, DataCollatorForSeq2Seq

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
ap.add_argument("--epochs", type=int, default=2)
ap.add_argument("--seed", type=int, default=42)
a = ap.parse_args()
tok = AutoTokenizer.from_pretrained(a.model)
model = AutoModelForCausalLM.from_pretrained(a.model, quantization_config=BitsAndBytesConfig(
    load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16), device_map="auto")
model = get_peft_model(prepare_model_for_kbit_training(model), LoraConfig(
    r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))


def enc(ex):  # loss hanya pada jawaban asisten
    p = tok.apply_chat_template(ex["messages"][:1], tokenize=False, add_generation_prompt=True)
    full = p + ex["messages"][1]["content"] + tok.eos_token
    ids, pl = tok(full)["input_ids"], len(tok(p)["input_ids"])
    return {"input_ids": ids, "attention_mask": [1] * len(ids), "labels": [-100] * pl + ids[pl:]}


ds = {s: load_dataset("json", data_files=f"sft/{s}.jsonl")["train"].map(enc, remove_columns=["messages"]) for s in ("train", "dev")}
MAXLEN = 3584  # prompt dengan 5 passage ~2.8k token; contoh lebih panjang dibuang agar jawaban tidak terpotong
ds = {k: v.filter(lambda e: len(e["input_ids"]) <= MAXLEN) for k, v in ds.items()}
print({k: len(v) for k, v in ds.items()}, flush=True)
class LossOnAnswer(Trainer):
    """Hitung logit hanya di posisi jawaban: logit penuh (3.5k token x 152k kosakata) membuat GPU 6 GB kehabisan memori."""
    def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
        labels = inputs.pop("labels")
        inner = model.base_model.model
        h = inner.model(input_ids=inputs["input_ids"], attention_mask=inputs["attention_mask"]).last_hidden_state
        tgt = labels[:, 1:]
        m = tgt != -100
        loss = torch.nn.functional.cross_entropy(inner.lm_head(h[:, :-1][m]).float(), tgt[m])
        return (loss, None) if return_outputs else loss


args = TrainingArguments("adapter", num_train_epochs=a.epochs, per_device_train_batch_size=1, gradient_accumulation_steps=8,
                         learning_rate=2e-4, fp16=True, logging_steps=5, eval_strategy="no", save_strategy="no",
                         seed=a.seed, report_to=[], gradient_checkpointing=True)
t = LossOnAnswer(model=model, args=args, train_dataset=ds["train"],
            data_collator=DataCollatorForSeq2Seq(tok, padding=True))
t.train()
model.save_pretrained("adapter")
json.dump(t.state.log_history, open("adapter/train_log.json", "w"), indent=1)
json.dump(vars(a) | {"lora_r": 16, "lr": 2e-4, "gpu": torch.cuda.get_device_name(0)}, open("adapter/run_config.json", "w"), indent=1)
