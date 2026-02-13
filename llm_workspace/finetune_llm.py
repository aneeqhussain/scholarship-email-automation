import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
    pipeline,
    logging,
)
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer

def finetune_model():
    # 1. Configuration
    model_id = "meta-llama/Meta-Llama-3-8B-Instruct" # Or "mistralai/Mistral-7B-v0.1"
    dataset_name = "fine_tuning_dataset.jsonl"
    new_model = "scholarship-email-assistant-llama3"

    # 2. Loading dataset
    dataset = load_dataset("json", data_files=dataset_name, split="train")

    # 3. Quantization Config (for 4-bit training)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=False,
    )

    # 4. Load Base Model
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        quantization_config=bnb_config,
        device_map={"": 0}
    )
    model.config.use_cache = False
    model.config.pretraining_tp = 1

    # 5. Load Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    # 6. LoRA Config
    peft_config = LoraConfig(
        lora_alpha=16,
        lora_dropout=0.1,
        r=64,
        bias="none",
        task_type="CAUSAL_LM",
    )

    # 7. Training Arguments
    training_arguments = TrainingArguments(
        output_dir="./results",
        num_train_epochs=3,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=1,
        optim="paged_adamw_32bit",
        save_steps=25,
        logging_steps=25,
        learning_rate=2e-4,
        weight_decay=0.001,
        fp16=True,
        bf16=False,
        max_grad_norm=0.3,
        max_steps=-1,
        warmup_ratio=0.03,
        group_by_length=True,
        lr_scheduler_type="constant",
        report_to="tensorboard"
    )

    # 8. SFT Trainer
    def formatting_prompts_func(example):
        output_text = f"### Instruction: {example['instruction']}\n### Input: {example['input']}\n### Response: {example['output']}"
        return output_text

    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        peft_config=peft_config,
        dataset_text_field="text", # We'll handle this in the formatting function if needed
        formatting_func=formatting_prompts_func,
        max_seq_length=1024,
        tokenizer=tokenizer,
        args=training_arguments,
        packing=False,
    )

    # 9. Train Model
    trainer.train()

    # 10. Save Model
    trainer.model.save_pretrained(new_model)
    print(f"Fine-tuning complete. Model saved as {new_model}")

if __name__ == "__main__":
    print("This script requires a GPU and significant libraries (transformers, peft, trl, accelerate, bitsandbytes).")
    print("If you don't have a GPU, consider using OpenAI's fine-tuning API or running this on Google Colab.")
    # finetune_model() # Uncomment to run
