"""
Ultra-Fast CPU Fine-tuning (30 minutes)
Uses GPT-2 Small (124M parameters) for rapid training
"""

import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
)
import time
import json

def finetune_fast():
    """
    Ultra-fast fine-tuning that completes in ~30 minutes on CPU.
    Uses GPT-2 Small (124M parameters) with aggressive optimizations.
    """
    
    start_time = time.time()
    
    # Configuration - Ultra-lightweight model
    model_id = "gpt2"  # 124M parameters - smallest and fastest
    dataset_name = "fine_tuning_dataset.jsonl"
    new_model = "scholarship-email-assistant-fast"
    
    print("=" * 70)
    print(">>> ULTRA-FAST CPU FINE-TUNING (30-MINUTE MODE)")
    print("=" * 70)
    print("\nConfiguration:")
    print("   - Model: TinyLlama-1.1B (CPU-friendly)")
    print("   - Method: LoRA (Parameter-efficient)")
    print("   - Device: CPU only")
    print("\nIMPORTANT:")
    print("   - This will be MUCH slower than GPU training")
    print("   - Estimated time: 4-12 hours on modern CPU")
    print("   - RAM usage: ~4-8GB")
    print("\nFor faster training, consider:")
    print("   - Google Colab (free GPU): https://colab.research.google.com")
    print("   - Kaggle Notebooks (free GPU): https://www.kaggle.com/code")
    
    # 1. Load dataset
    print("[1/5] Loading dataset...")
    dataset = load_dataset("json", data_files=dataset_name, split="train")
    
    # Use only a subset for ultra-fast training
    max_samples = 200  # Limit samples for speed
    if len(dataset) > max_samples:
        dataset = dataset.select(range(max_samples))
        print(f"   >> Using {max_samples} samples for fast training")
    
    print(f"   >> Loaded {len(dataset)} training examples")
    
    # Split dataset
    dataset = dataset.train_test_split(test_size=0.1, seed=42)
    train_dataset = dataset["train"]
    eval_dataset = dataset["test"]
    
    # 2. Load tokenizer
    print("\n[2/5] Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"
    
    # 3. Load model
    print("\n[3/5] Loading GPT-2 model...")
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float32,
    )
    model.resize_token_embeddings(len(tokenizer))
    
    print(f"   >> Model loaded ({model.num_parameters():,} parameters)")
    
    # 4. Prepare dataset
    def format_prompt(example):
        """Format examples for training"""
        text = f"""### Instruction: {example['instruction']}
### Input: {example['input']}
### Response: {example['output']}{tokenizer.eos_token}"""
        return {"text": text}
    
    print("\n[4/5] Formatting and tokenizing dataset...")
    train_dataset = train_dataset.map(format_prompt, remove_columns=train_dataset.column_names)
    eval_dataset = eval_dataset.map(format_prompt, remove_columns=eval_dataset.column_names)
    
    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            max_length=256,  # Short sequences for speed
            padding="max_length",
        )
    
    train_dataset = train_dataset.map(tokenize_function, batched=True, remove_columns=["text"])
    eval_dataset = eval_dataset.map(tokenize_function, batched=True, remove_columns=["text"])
    
    train_dataset.set_format(type="torch", columns=["input_ids", "attention_mask"])
    eval_dataset.set_format(type="torch", columns=["input_ids", "attention_mask"])
    
    print("   >> Dataset prepared")
    
    # 5. Training arguments - ULTRA FAST settings
    print("\n[5/5] Setting up ultra-fast training configuration...")
    training_args = TrainingArguments(
        output_dir="./results_fast",
        num_train_epochs=1,  # Single epoch for speed
        per_device_train_batch_size=4,  # Larger batch for CPU
        per_device_eval_batch_size=4,
        learning_rate=5e-5,
        weight_decay=0.01,
        logging_steps=5,
        save_steps=100,
        eval_steps=100,
        eval_strategy="steps",
        save_total_limit=1,
        fp16=False,
        dataloader_num_workers=0,  # No multiprocessing overhead
        report_to="none",
        gradient_accumulation_steps=1,
        max_steps=50,  # Limit total steps for speed
    )
    
    # 6. Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,
    )
    
    # 7. Initialize trainer
    print("\nInitializing trainer...")
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        data_collator=data_collator,
    )
    
    # 8. Train
    print("\n" + "=" * 70)
    print(">>> STARTING TRAINING")
    print("=" * 70)
    print("Estimated time: 20-30 minutes")
    print("You can monitor progress below...")
    print("=" * 70 + "\n")
    
    try:
        trainer.train()
        
        elapsed_time = time.time() - start_time
        print("\n" + "=" * 70)
        print(f">>> TRAINING COMPLETE in {elapsed_time/60:.1f} minutes!")
        print("=" * 70)
        
        # 9. Save model
        print(f"\nSaving model to '{new_model}'...")
        model.save_pretrained(new_model)
        tokenizer.save_pretrained(new_model)
        print("   >> Model saved!")
        
        # 10. Quick evaluation
        print("\nRunning quick evaluation...")
        eval_results = trainer.evaluate()
        print(f"   Loss: {eval_results['eval_loss']:.4f}")
        
        # 11. Save training info
        info = {
            "model": model_id,
            "training_time_minutes": elapsed_time / 60,
            "samples_used": len(train_dataset),
            "eval_loss": eval_results['eval_loss'],
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(f"{new_model}/training_info.json", "w") as f:
            json.dump(info, f, indent=2)
        
        print("\n" + "=" * 70)
        print(">>> ALL DONE!")
        print("=" * 70)
        print(f"\nYour model is saved in: {new_model}/")
        print(f"Total time: {elapsed_time/60:.1f} minutes")
        print("\nNext steps:")
        print("   1. Test the model with test_model.py")
        print("   2. Integrate into your application")
        print("=" * 70)
        
    except KeyboardInterrupt:
        print("\n>>> Training interrupted!")
        elapsed_time = time.time() - start_time
        print(f"Ran for {elapsed_time/60:.1f} minutes")
        print("Saving checkpoint...")
        trainer.save_model("./checkpoint_interrupted")
        print(">> Checkpoint saved!")
    
    except Exception as e:
        print(f"\n>>> Error during training: {e}")
        raise

if __name__ == "__main__":
    finetune_fast()
